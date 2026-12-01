"use client";

import { ReactNode, useCallback, useEffect, useMemo, useState } from "react";
import {
  Archive,
  CalendarClock,
  CheckCheck,
  ClipboardCheck,
  ClipboardSignature,
  Clapperboard,
  CreditCard,
  Home,
  Inbox,
  LayoutDashboard,
  LogOut,
  Menu,
  Music2,
  Plus,
  RefreshCw,
  Save,
  Send,
  UserRound,
  Users,
  X,
} from "lucide-react";
import { useRouter } from "next/navigation";
import {
  AdminProfile,
  AttendanceRecord,
  ClassRecord,
  ClassEnquiry,
  CommunicationReminder,
  ConsentForm,
  DanceOption,
  GradeVideo,
  PaymentChange,
  PaymentOption,
  PaymentPeriod,
  PaymentSummary,
  Program,
  SchoolSummary,
  Student,
  StudentPayment,
  Teacher,
  apiGet,
  apiPatch,
  apiPost,
  getApiErrorMessage,
} from "@/lib/api";
import { reminderStatusLabel, whatsAppNumber } from "@/lib/notifications";

type SectionKey =
  | "dashboard"
  | "students"
  | "teachers"
  | "enquiries"
  | "school-setup"
  | "attendance"
  | "payments"
  | "grade-videos"
  | "consent-forms"
  | "reminders";

type LoadState = "loading" | "ready" | "error";

const sections = [
  { key: "dashboard", label: "Dashboard", icon: LayoutDashboard, disabled: false },
  { key: "students", label: "Students", icon: Users, disabled: false },
  { key: "enquiries", label: "Enquiries", icon: Inbox, disabled: false },
  { key: "school-setup", label: "School setup", icon: Music2, disabled: false },
  { key: "attendance", label: "Attendance", icon: ClipboardCheck, disabled: false },
  { key: "payments", label: "Payments", icon: CreditCard, disabled: false },
  { key: "grade-videos", label: "Grade videos", icon: Clapperboard, disabled: false },
  { key: "consent-forms", label: "Consent forms", icon: ClipboardSignature, disabled: false },
  { key: "reminders", label: "Reminders", icon: CalendarClock, disabled: false },
  { key: "teachers", label: "Teachers", icon: UserRound, disabled: true },
] as const;

const emptySchoolSummary: SchoolSummary = {
  active_student_count: 0,
  active_class_count: 0,
  active_program_count: 0,
};

const emptyPaymentSummary: PaymentSummary = {
  paid_count: 0,
  pending_count: 0,
  overdue_count: 0,
  total_count: 0,
};

export default function AdminPage() {
  const router = useRouter();
  const [admin, setAdmin] = useState<AdminProfile | null>(null);
  const [activeSection, setActiveSection] = useState<SectionKey>("dashboard");
  const [isNavOpen, setIsNavOpen] = useState(false);
  const [loadState, setLoadState] = useState<LoadState>("loading");
  const [message, setMessage] = useState("");
  const [schoolSummary, setSchoolSummary] = useState(emptySchoolSummary);
  const [paymentSummary, setPaymentSummary] = useState(emptyPaymentSummary);
  const [students, setStudents] = useState<Student[]>([]);
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [enquiries, setEnquiries] = useState<ClassEnquiry[]>([]);
  const [classes, setClasses] = useState<ClassRecord[]>([]);
  const [attendanceRecords, setAttendanceRecords] = useState<AttendanceRecord[]>([]);
  const [programs, setPrograms] = useState<Program[]>([]);
  const [danceOptions, setDanceOptions] = useState<DanceOption[]>([]);
  const [paymentOptions, setPaymentOptions] = useState<PaymentOption[]>([]);
  const [paymentPeriods, setPaymentPeriods] = useState<PaymentPeriod[]>([]);
  const [studentPayments, setStudentPayments] = useState<StudentPayment[]>([]);
  const [gradeVideos, setGradeVideos] = useState<GradeVideo[]>([]);
  const [consentForms, setConsentForms] = useState<ConsentForm[]>([]);
  const [reminders, setReminders] = useState<CommunicationReminder[]>([]);

  const loadAll = useCallback(async () => {
    setLoadState("loading");
    setMessage("");
    try {
      const [
        schoolSummaryResponse,
        paymentSummaryResponse,
        studentsResponse,
        teachersResponse,
        enquiriesResponse,
        classesResponse,
        attendanceResponse,
        programsResponse,
        danceOptionsResponse,
        paymentOptionsResponse,
        paymentPeriodsResponse,
        studentPaymentsResponse,
        gradeVideosResponse,
        consentFormsResponse,
        remindersResponse,
      ] = await Promise.all([
        apiGet<SchoolSummary>("/admin/school/summary"),
        apiGet<PaymentSummary>("/admin/payments/summary"),
        apiGet<{ students: Student[] }>("/admin/school/students?active_only=false"),
        apiGet<{ teachers: Teacher[] }>("/admin/school/teachers?active_only=false"),
        apiGet<{ enquiries: ClassEnquiry[] }>("/admin/school/enquiries"),
        apiGet<{ classes: ClassRecord[] }>("/admin/school/classes?active_only=false"),
        apiGet<{ attendance_records: AttendanceRecord[] }>("/admin/school/attendance"),
        apiGet<{ programs: Program[] }>("/admin/school/programs?active_only=false"),
        apiGet<{ dance_options: DanceOption[] }>(
          "/admin/school/dance-options?active_only=false",
        ),
        apiGet<{ payment_options: PaymentOption[] }>(
          "/admin/payments/options?active_only=false",
        ),
        apiGet<{ payment_periods: PaymentPeriod[] }>(
          "/admin/payments/periods?active_only=false",
        ),
        apiGet<{ student_payments: StudentPayment[] }>(
          "/admin/payments/student-payments",
        ),
        apiGet<{ grade_videos: GradeVideo[] }>(
          "/admin/school/grade-videos?active_only=false",
        ),
        apiGet<{ consent_forms: ConsentForm[] }>("/admin/school/consent-forms"),
        apiGet<{ reminders: CommunicationReminder[] }>("/admin/school/reminders"),
      ]);
      setSchoolSummary(schoolSummaryResponse);
      setPaymentSummary(paymentSummaryResponse);
      setStudents(studentsResponse.students);
      setTeachers(teachersResponse.teachers);
      setEnquiries(enquiriesResponse.enquiries);
      setClasses(classesResponse.classes);
      setAttendanceRecords(attendanceResponse.attendance_records);
      setPrograms(programsResponse.programs);
      setDanceOptions(danceOptionsResponse.dance_options);
      setPaymentOptions(paymentOptionsResponse.payment_options);
      setPaymentPeriods(paymentPeriodsResponse.payment_periods);
      setStudentPayments(studentPaymentsResponse.student_payments);
      setGradeVideos(gradeVideosResponse.grade_videos);
      setConsentForms(consentFormsResponse.consent_forms);
      setReminders(remindersResponse.reminders);
      setLoadState("ready");
    } catch (caught) {
      setLoadState("error");
      setMessage(getApiErrorMessage(caught));
    }
  }, []);

  useEffect(() => {
    let isMounted = true;
    apiGet<{ admin: AdminProfile }>("/auth/me")
      .then((response) => {
        if (!isMounted) return;
        setAdmin(response.admin);
        void loadAll();
      })
      .catch(() => {
        if (isMounted) router.replace("/login");
      });
    return () => {
      isMounted = false;
    };
  }, [loadAll, router]);

  async function logout() {
    await apiPost("/auth/logout", {});
    router.replace("/login");
  }

  function openSection(section: SectionKey) {
    setActiveSection(section);
    setIsNavOpen(false);
  }

  const activeTitle = useMemo(
    () => sections.find((section) => section.key === activeSection)?.label ?? "Dashboard",
    [activeSection],
  );

  if (!admin) {
    return (
      <main className="loading-screen">
        <div className="loader-panel">
          <RefreshCw className="spin" size={22} />
          Checking session
        </div>
      </main>
    );
  }

  return (
    <main className="admin-app">
      <aside className={`sidebar ${isNavOpen ? "open" : ""}`}>
        <div className="sidebar-header">
          <div>
            <p className="eyebrow">Natyarasa</p>
            <h1>School Admin</h1>
          </div>
          <button
            aria-label="Close navigation"
            className="icon-button mobile-only"
            onClick={() => setIsNavOpen(false)}
            type="button"
          >
            <X size={18} />
          </button>
        </div>
        <nav className="nav-list" aria-label="Admin sections">
          {sections.map((section) => {
            const Icon = section.icon;
            return (
              <button
                className={[
                  activeSection === section.key ? "active" : "",
                  section.disabled ? "disabled" : "",
                ]
                  .filter(Boolean)
                  .join(" ")}
                disabled={section.disabled}
                key={section.key}
                onClick={() => {
                  if (!section.disabled) openSection(section.key);
                }}
                type="button"
              >
                <Icon size={18} />
                <span>{section.label}</span>
                {section.disabled ? <small>Paused</small> : null}
              </button>
            );
          })}
        </nav>
        <div className="admin-identity">
          <span>{admin.display_name}</span>
          <button className="ghost-action" onClick={() => router.push("/")} type="button">
            <Home size={16} />
            Home page
          </button>
          <button className="ghost-action" onClick={logout} type="button">
            <LogOut size={16} />
            Sign out
          </button>
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <button
            aria-label="Open navigation"
            className="icon-button mobile-only"
            onClick={() => setIsNavOpen(true)}
            type="button"
          >
            <Menu size={20} />
          </button>
          <div>
            <p className="eyebrow">Director console</p>
            <h2>{activeTitle}</h2>
          </div>
          <button className="secondary-action" onClick={loadAll} type="button">
            <RefreshCw size={16} />
            Refresh
          </button>
        </header>

        {message ? <div className={`alert ${loadState === "error" ? "error" : ""}`}>{message}</div> : null}
        {loadState === "loading" ? <SkeletonDashboard /> : null}
        {loadState !== "loading" ? (
          <AdminContent
            activeSection={activeSection}
            attendanceRecords={attendanceRecords}
            classes={classes}
            consentForms={consentForms}
            danceOptions={danceOptions}
            enquiries={enquiries}
            gradeVideos={gradeVideos}
            onChange={loadAll}
            paymentOptions={paymentOptions}
            paymentPeriods={paymentPeriods}
            paymentSummary={paymentSummary}
            programs={programs}
            schoolSummary={schoolSummary}
            setActiveSection={openSection}
            setMessage={setMessage}
            studentPayments={studentPayments}
            students={students}
            teachers={teachers}
            reminders={reminders}
          />
        ) : null}
      </section>
    </main>
  );
}

function AdminContent(props: {
  activeSection: SectionKey;
  attendanceRecords: AttendanceRecord[];
  classes: ClassRecord[];
  consentForms: ConsentForm[];
  danceOptions: DanceOption[];
  enquiries: ClassEnquiry[];
  gradeVideos: GradeVideo[];
  onChange: () => Promise<void>;
  paymentOptions: PaymentOption[];
  paymentPeriods: PaymentPeriod[];
  paymentSummary: PaymentSummary;
  programs: Program[];
  schoolSummary: SchoolSummary;
  setActiveSection: (section: SectionKey) => void;
  setMessage: (message: string) => void;
  studentPayments: StudentPayment[];
  students: Student[];
  teachers: Teacher[];
  reminders: CommunicationReminder[];
}) {
  if (props.activeSection === "dashboard") {
    return <Dashboard {...props} />;
  }
  if (props.activeSection === "students") return <StudentsScreen {...props} />;
  if (props.activeSection === "enquiries") return <EnquiriesScreen {...props} />;
  if (props.activeSection === "school-setup") return <SchoolSetupScreen {...props} />;
  if (props.activeSection === "attendance") return <AttendanceScreen {...props} />;
  if (props.activeSection === "payments") return <PaymentsScreen {...props} />;
  if (props.activeSection === "grade-videos") return <GradeVideosScreen {...props} />;
  if (props.activeSection === "consent-forms") return <ConsentFormsScreen {...props} />;
  return <RemindersScreen {...props} />;
}

function Dashboard(props: {
  classes: ClassRecord[];
  paymentSummary: PaymentSummary;
  programs: Program[];
  schoolSummary: SchoolSummary;
  setActiveSection: (section: SectionKey) => void;
  students: Student[];
  teachers: Teacher[];
}) {
  return (
    <div className="screen-stack">
      <section className="metric-grid" aria-label="Dashboard summaries">
        <MetricCard
          action={() => props.setActiveSection("students")}
          label="Active students"
          tone="aqua"
          value={props.schoolSummary.active_student_count}
        />
        <MetricCard
          action={() => props.setActiveSection("school-setup")}
          label="Active classes"
          tone="coral"
          value={props.schoolSummary.active_class_count}
        />
        <MetricCard
          action={() => props.setActiveSection("school-setup")}
          label="Active programs"
          tone="gold"
          value={props.schoolSummary.active_program_count}
        />
        <MetricCard
          action={() => props.setActiveSection("payments")}
          label="Payment records"
          tone="violet"
          value={props.paymentSummary.total_count}
        />
      </section>
      <section className="insight-grid">
        <div className="panel">
          <PanelTitle title="Payment status" />
          <div className="status-strip">
            <StatusPill label="Paid" value={props.paymentSummary.paid_count} />
            <StatusPill label="Pending" value={props.paymentSummary.pending_count} />
            <StatusPill label="Overdue" value={props.paymentSummary.overdue_count} />
          </div>
        </div>
        <div className="panel">
          <PanelTitle title="Recent records" />
          <div className="compact-list">
            <span>{props.students.length} student records</span>
            <span>{props.teachers.length} teacher records</span>
            <span>{props.classes.length} class records</span>
            <span>{props.programs.length} program records</span>
          </div>
        </div>
      </section>
    </div>
  );
}

function StudentsScreen(props: CommonScreenProps) {
  async function issuePortalInvite(student: Student) {
    props.setMessage("");
    try {
      const response = await apiPost<{
        created_count: number;
        invite_url: string;
        skipped_count: number;
      }>(`/admin/school/students/${student.id}/portal-invite`, {
        base_url: window.location.origin,
        channels: ["email", "whatsapp"],
        expires_in_days: 14,
      });
      await props.onChange();
      // The admin may need to send the link by hand (e.g. WhatsApp), so hand it over directly.
      const copied = await navigator.clipboard
        ?.writeText(response.invite_url)
        .then(() => true, () => false);
      props.setMessage(
        `Portal invite created. Link${copied ? " (copied)" : ""}: ${response.invite_url} — also added to the outbox for ${student.first_name ?? "the student"}.`,
      );
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    }
  }

  const fields = [
    { name: "first_name", label: "First name", required: true },
    { name: "last_name", label: "Last name" },
    { name: "contact_email", label: "Email", type: "email" },
    { name: "contact_phone", label: "Phone" },
    { name: "guardian_name", label: "Guardian" },
  ];
  return (
    <CrudScreen
      archivePath={(id) => `/admin/school/students/${id}/archive`}
      columns={[
        ["Name", (row: Student) => displayStudent(row)],
        ["Contact", (row: Student) => row.contact_email ?? row.contact_phone ?? "None"],
        ["Status", (row: Student) => row.status],
      ]}
      createPath="/admin/school/students"
      fields={fields}
      records={props.students}
      title="Students"
      updatePath={(id) => `/admin/school/students/${id}`}
      extraAction={(student) =>
        student.status === "active" ? (
          <button
            className="icon-text-action"
            onClick={() => void issuePortalInvite(student)}
            type="button"
          >
            <Send size={15} />
            Invite
          </button>
        ) : null
      }
      {...props}
    />
  );
}

function EnquiriesScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      columns={[
        ["Student", (row: ClassEnquiry) => row.student_name],
        ["Contact", (row: ClassEnquiry) => row.contact_email ?? row.contact_phone ?? "None"],
        ["Class", (row: ClassEnquiry) => row.interested_class ?? "Unspecified"],
        ["Status", (row: ClassEnquiry) => row.status],
      ]}
      createPath="/public/school/enquiries"
      fields={[
        { name: "student_name", label: "Student name", required: true },
        { name: "guardian_name", label: "Guardian" },
        { name: "contact_email", label: "Email", type: "email" },
        { name: "contact_phone", label: "Phone" },
        { name: "interested_class", label: "Interested class" },
        { name: "student_age", label: "Student age" },
        { name: "message", label: "Message" },
        {
          name: "status",
          label: "Status",
          required: true,
          options: [
            ["new", "New"],
            ["contacted", "Contacted"],
            ["joined", "Joined"],
            ["closed", "Closed"],
          ],
        },
      ]}
      records={props.enquiries}
      title="Enquiries"
      updatePath={(id) => `/admin/school/enquiries/${id}`}
      {...props}
    />
  );
}

function SchoolSetupScreen(props: CommonScreenProps) {
  return (
    <div className="screen-stack">
      <div className="section-note">
        Programs, classes, and dance options are managed together because they define
        the school timetable and curriculum structure.
      </div>
      <ClassesScreen {...props} />
      <ProgramsScreen {...props} />
      <DanceOptionsScreen {...props} />
    </div>
  );
}

function ClassesScreen(props: CommonScreenProps) {
  const fields = [
    { name: "name", label: "Class name", required: true },
    { name: "schedule_label", label: "Schedule", required: true },
    { name: "capacity", label: "Capacity", type: "number" },
    {
      name: "program_id",
      label: "Program",
      options: props.programs
        .filter(isActive)
        .map((program) => option(program.id, program.title)),
    },
    {
      name: "dance_option_id",
      label: "Dance option",
      options: props.danceOptions
        .filter(isActive)
        .map((danceOption) => option(danceOption.id, danceOption.name)),
    },
  ];
  return (
    <CrudScreen
      archivePath={(id) => `/admin/school/classes/${id}/archive`}
      columns={[
        ["Class", (row: ClassRecord) => row.name],
        ["Schedule", (row: ClassRecord) => row.schedule_label],
        ["Status", (row: ClassRecord) => row.status],
      ]}
      createPath="/admin/school/classes"
      fields={fields}
      records={props.classes}
      title="Classes"
      updatePath={(id) => `/admin/school/classes/${id}`}
      {...props}
    />
  );
}

function AttendanceScreen(props: CommonScreenProps) {
  const [classId, setClassId] = useState("");
  const [studentIds, setStudentIds] = useState<string[]>([]);
  const [sessionDate, setSessionDate] = useState(new Date().toISOString().slice(0, 10));
  const [status, setStatus] = useState("present");
  const [notes, setNotes] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  const filteredStudents = props.students
    .filter(isActive)
    .filter((student) =>
      classId
        ? student.assignments?.some(
            (assignment) =>
              assignment.class_id === classId && assignment.status === "active",
          )
        : false,
    );

  async function submitAttendance() {
    props.setMessage("");
    if (!classId || !sessionDate || studentIds.length === 0) {
      props.setMessage("Choose a class, date, and at least one student.");
      return;
    }
    setIsSaving(true);
    try {
      await Promise.all(
        studentIds.map((studentId) =>
          apiPost("/admin/school/attendance", {
            class_id: classId,
            notes,
            session_date: sessionDate,
            status,
            student_id: studentId,
          }),
        ),
      );
      setStudentIds([]);
      setNotes("");
      await props.onChange();
      props.setMessage("Attendance updated.");
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <section className="management-layout">
      <div className="panel">
        <PanelTitle title="Attendance records" />
        <ResponsiveTable
          columns={[
            [
              "Student",
              (row: AttendanceRecord) =>
                displayStudent(
                  props.students.find((student) => student.id === row.student_id),
                ),
            ],
            [
              "Class",
              (row: AttendanceRecord) =>
                props.classes.find((danceClass) => danceClass.id === row.class_id)
                  ?.name ?? "Unknown",
            ],
            ["Date", (row: AttendanceRecord) => row.session_date],
            ["Status", (row: AttendanceRecord) => row.status],
          ]}
          records={props.attendanceRecords}
        />
      </div>
      <div className="panel form-panel">
        <PanelTitle title="Mark attendance" />
        <div className="form-grid">
          <label>
            <span>Class</span>
            <select
              onChange={(event) => {
                setClassId(event.target.value);
                setStudentIds([]);
              }}
              required
              value={classId}
            >
              <option value="">Select class</option>
              {props.classes.filter(isActive).map((danceClass) => (
                <option key={danceClass.id} value={danceClass.id}>
                  {danceClass.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            <span>Class date</span>
            <input
              onChange={(event) => setSessionDate(event.target.value)}
              required
              type="date"
              value={sessionDate}
            />
          </label>
          <label>
            <span>Status</span>
            <select onChange={(event) => setStatus(event.target.value)} value={status}>
              <option value="present">Present</option>
              <option value="absent">Absent</option>
              <option value="late">Late</option>
              <option value="excused">Excused</option>
            </select>
          </label>
          <label className="wide-field">
            <span>Students</span>
            <select
              multiple
              onChange={(event) =>
                setStudentIds(
                  Array.from(event.target.selectedOptions).map((item) => item.value),
                )
              }
              size={Math.min(Math.max(filteredStudents.length, 4), 9)}
              value={studentIds}
            >
              {filteredStudents.map((student) => (
                <option key={student.id} value={student.id}>
                  {displayStudent(student)}
                </option>
              ))}
            </select>
          </label>
          <label className="wide-field">
            <span>Notes</span>
            <input onChange={(event) => setNotes(event.target.value)} value={notes} />
          </label>
          <button
            className="primary-action"
            disabled={isSaving}
            onClick={submitAttendance}
            type="button"
          >
            <Save size={17} />
            {isSaving ? "Saving" : "Mark selected students"}
          </button>
        </div>
      </div>
    </section>
  );
}

function ProgramsScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      archivePath={(id) => `/admin/school/programs/${id}/archive`}
      columns={[
        ["Program", (row: Program) => row.title],
        ["Level", (row: Program) => row.level ?? "Unspecified"],
        ["Status", (row: Program) => row.status],
      ]}
      createPath="/admin/school/programs"
      fields={[
        { name: "title", label: "Title", required: true },
        { name: "level", label: "Level" },
        { name: "age_group", label: "Age group" },
        { name: "description", label: "Description" },
      ]}
      records={props.programs}
      title="Programs"
      updatePath={(id) => `/admin/school/programs/${id}`}
      {...props}
    />
  );
}

function DanceOptionsScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      archivePath={(id) => `/admin/school/dance-options/${id}/archive`}
      columns={[
        ["Dance option", (row: DanceOption) => row.name],
        ["Description", (row: DanceOption) => row.description ?? "None"],
        ["Status", (row: DanceOption) => row.status],
      ]}
      createPath="/admin/school/dance-options"
      fields={[
        { name: "name", label: "Name", required: true },
        { name: "description", label: "Description" },
      ]}
      records={props.danceOptions}
      title="Dance options"
      updatePath={(id) => `/admin/school/dance-options/${id}`}
      {...props}
    />
  );
}

function PaymentsScreen(props: CommonScreenProps) {
  return (
    <div className="screen-stack">
      <div className="section-note">
        Manage payment options, term or monthly periods, and individual student payment
        records from one place.
      </div>
      <StudentPaymentsScreen {...props} />
      <PaymentOptionsScreen {...props} />
      <PaymentPeriodsScreen {...props} />
    </div>
  );
}

function PaymentOptionsScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      archivePath={(id) => `/admin/payments/options/${id}/archive`}
      columns={[
        ["Option", (row: PaymentOption) => row.name],
        ["Description", (row: PaymentOption) => row.description ?? "None"],
        ["Status", (row: PaymentOption) => row.status],
      ]}
      createPath="/admin/payments/options"
      fields={[
        { name: "name", label: "Name", required: true },
        { name: "description", label: "Description" },
      ]}
      records={props.paymentOptions}
      title="Payment options"
      updatePath={(id) => `/admin/payments/options/${id}`}
      {...props}
    />
  );
}

function PaymentPeriodsScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      archivePath={(id) => `/admin/payments/periods/${id}/archive`}
      columns={[
        ["Period", (row: PaymentPeriod) => row.label],
        ["Type", (row: PaymentPeriod) => row.period_type],
        ["Status", (row: PaymentPeriod) => row.status],
      ]}
      createPath="/admin/payments/periods"
      fields={[
        { name: "label", label: "Label", required: true },
        {
          name: "period_type",
          label: "Type",
          required: true,
          options: [
            ["month", "Month"],
            ["term", "Term"],
            ["custom", "Custom"],
          ],
        },
        { name: "start_date", label: "Start date", type: "date" },
        { name: "end_date", label: "End date", type: "date" },
      ]}
      records={props.paymentPeriods}
      title="Payment periods"
      updatePath={(id) => `/admin/payments/periods/${id}`}
      {...props}
    />
  );
}

function PaymentHistory({ changes }: { changes: PaymentChange[] }) {
  if (!changes.length) return null;
  return (
    <details>
      <summary>History ({changes.length})</summary>
      <ul>
        {changes.map((change) => (
          <li key={change.id}>
            {new Date(change.created_at).toLocaleString("en-GB", {
              dateStyle: "medium",
              timeStyle: "short",
            })}
            , {change.changed_by ?? "Unknown admin"}:{" "}
            {Object.entries(change.changes)
              .map(([field, [from, to]]) => `${field.replace(/_/g, " ")} ${from ?? "–"} → ${to ?? "–"}`)
              .join("; ")}
          </li>
        ))}
      </ul>
    </details>
  );
}

function StudentPaymentsScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      columns={[
        [
          "Student",
          (row: StudentPayment) =>
            displayStudent(props.students.find((student) => student.id === row.student_id)),
        ],
        [
          "Period",
          (row: StudentPayment) =>
            props.paymentPeriods.find((period) => period.id === row.payment_period_id)
              ?.label ?? "Unknown",
        ],
        ["Status", (row: StudentPayment) => row.status],
      ]}
      createPath="/admin/payments/student-payments"
      fields={[
        {
          name: "student_id",
          label: "Student",
          required: true,
          options: props.students
            .filter(isActive)
            .map((student) => option(student.id, displayStudent(student))),
        },
        {
          name: "payment_period_id",
          label: "Period",
          required: true,
          options: props.paymentPeriods
            .filter(isActive)
            .map((period) => option(period.id, period.label)),
        },
        {
          name: "payment_option_id",
          label: "Payment option",
          options: props.paymentOptions
            .filter(isActive)
            .map((paymentOption) => option(paymentOption.id, paymentOption.name)),
        },
        {
          name: "status",
          label: "Status",
          required: true,
          options: [
            ["paid", "Paid"],
            ["pending", "Pending"],
            ["overdue", "Overdue"],
          ],
        },
        { name: "amount_due", label: "Amount due", type: "number" },
        { name: "amount_paid", label: "Amount paid", type: "number" },
        { name: "due_date", label: "Due date", type: "date" },
        { name: "paid_on", label: "Paid on", type: "date" },
        { name: "notes", label: "Notes" },
      ]}
      extraAction={(row: StudentPayment) => <PaymentHistory changes={row.changes ?? []} />}
      records={props.studentPayments}
      title="Student payments"
      updatePath={(id) => `/admin/payments/student-payments/${id}`}
      {...props}
    />
  );
}

function GradeVideosScreen(props: CommonScreenProps) {
  return (
    <CrudScreen
      archivePath={(id) => `/admin/school/grade-videos/${id}/archive`}
      columns={[
        ["Title", (row: GradeVideo) => row.title],
        ["Grade", (row: GradeVideo) => row.grade],
        ["URL", (row: GradeVideo) => row.video_url],
        ["Status", (row: GradeVideo) => row.status],
      ]}
      createPath="/admin/school/grade-videos"
      fields={[
        { name: "title", label: "Title", required: true },
        { name: "grade", label: "Grade", required: true },
        { name: "video_url", label: "Video URL", required: true, type: "url" },
        { name: "description", label: "Description" },
      ]}
      records={props.gradeVideos}
      title="Grade videos"
      updatePath={(id) => `/admin/school/grade-videos/${id}`}
      {...props}
    />
  );
}

function ConsentFormsScreen(props: CommonScreenProps) {
  return (
    <section className="management-layout single-panel">
      <div className="section-note">
        Consent form templates can be uploaded later. This checklist is already linked
        to students and classes so signed status can be tracked per student.
      </div>
      <div className="panel">
        <PanelTitle title="Consent checklist" />
        <ResponsiveTable
          columns={[
            [
              "Student",
              (row: ConsentForm) =>
                displayStudent(
                  props.students.find((student) => student.id === row.student_id),
                ),
            ],
            [
              "Class",
              (row: ConsentForm) =>
                props.classes.find((danceClass) => danceClass.id === row.class_id)
                  ?.name ?? "Not assigned",
            ],
            ["Delivery", (row: ConsentForm) => row.delivery_methods],
            [
              "Recipient",
              (row: ConsentForm) =>
                row.recipient_email ?? row.recipient_phone ?? "None",
            ],
            [
              "Signed",
              (row: ConsentForm) => (row.signed_at ? "Signed" : "Not signed"),
            ],
            ["Status", (row: ConsentForm) => row.status],
          ]}
          records={props.consentForms}
        />
      </div>
    </section>
  );
}

function RemindersScreen(props: CommonScreenProps) {
  const [classReminder, setClassReminder] = useState({
    channels: ["email", "whatsapp"],
    class_id: "",
    message: "",
    scheduled_for: "",
    session_date: "",
    subject: "Natyarasa class reminder",
  });
  const [announcement, setAnnouncement] = useState({
    audience: "all_students",
    category: "general",
    channels: ["email", "whatsapp"],
    class_id: "",
    message: "",
    scheduled_for: "",
    student_ids: [] as string[],
    subject: "",
  });
  const activeClasses = props.classes.filter(isActive);
  const activeStudents = props.students.filter(isActive);

  function updateChannels(
    channels: string[],
    value: string,
    checked: boolean,
  ): string[] {
    const next = checked
      ? Array.from(new Set([...channels, value]))
      : channels.filter((channel) => channel !== value);
    return next.length ? next : channels;
  }

  async function markSent(reminder: CommunicationReminder) {
    props.setMessage("");
    try {
      await apiPatch(`/admin/school/reminders/${reminder.id}`, { status: "sent" });
      await props.onChange();
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    }
  }

  async function submitClassReminder() {
    props.setMessage("");
    if (!classReminder.class_id || !classReminder.subject || !classReminder.message) {
      props.setMessage("Choose a class, subject, and message for the reminder.");
      return;
    }
    try {
      const payload = {
        ...classReminder,
        scheduled_for: toUtc(classReminder.scheduled_for),
        session_date: classReminder.session_date || null,
      };
      const response = await apiPost<QueuedMessages>("/admin/school/reminders/class", payload);
      props.setMessage(queuedMessage(response));
      setClassReminder((current) => ({ ...current, message: "", session_date: "" }));
      await props.onChange();
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    }
  }

  async function submitAnnouncement() {
    props.setMessage("");
    if (!announcement.subject || !announcement.message) {
      props.setMessage("Add a subject and message for the announcement.");
      return;
    }
    if (announcement.audience === "class" && !announcement.class_id) {
      props.setMessage("Choose a class for this announcement.");
      return;
    }
    if (announcement.audience === "students" && announcement.student_ids.length === 0) {
      props.setMessage("Choose at least one student for this announcement.");
      return;
    }
    try {
      const payload = {
        ...announcement,
        class_id: announcement.audience === "class" ? announcement.class_id : null,
        scheduled_for: toUtc(announcement.scheduled_for),
        student_ids:
          announcement.audience === "students" ? announcement.student_ids : [],
      };
      const response = await apiPost<QueuedMessages>(
        "/admin/school/reminders/announcements",
        payload,
      );
      props.setMessage(queuedMessage(response));
      setAnnouncement((current) => ({ ...current, message: "", subject: "" }));
      await props.onChange();
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    }
  }

  return (
    <section className="management-layout">
      <div className="panel form-panel">
        <PanelTitle title="Class reminders" />
        <div className="form-grid">
          <label>
            <span>Class</span>
            <select
              onChange={(event) =>
                setClassReminder((current) => ({
                  ...current,
                  class_id: event.target.value,
                }))
              }
              value={classReminder.class_id}
            >
              <option value="">Select class</option>
              {activeClasses.map((danceClass) => (
                <option key={danceClass.id} value={danceClass.id}>
                  {danceClass.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            <span>Class date</span>
            <input
              onChange={(event) =>
                setClassReminder((current) => ({
                  ...current,
                  session_date: event.target.value,
                }))
              }
              type="date"
              value={classReminder.session_date}
            />
          </label>
          <label>
            <span>Schedule send time</span>
            <input
              onChange={(event) =>
                setClassReminder((current) => ({
                  ...current,
                  scheduled_for: event.target.value,
                }))
              }
              type="datetime-local"
              value={classReminder.scheduled_for}
            />
          </label>
          <ChannelPicker
            channels={classReminder.channels}
            onChange={(value, checked) =>
              setClassReminder((current) => ({
                ...current,
                channels: updateChannels(current.channels, value, checked),
              }))
            }
          />
          <label className="wide-field">
            <span>Subject</span>
            <input
              onChange={(event) =>
                setClassReminder((current) => ({
                  ...current,
                  subject: event.target.value,
                }))
              }
              value={classReminder.subject}
            />
          </label>
          <label className="wide-field">
            <span>Message</span>
            <textarea
              onChange={(event) =>
                setClassReminder((current) => ({
                  ...current,
                  message: event.target.value,
                }))
              }
              rows={4}
              value={classReminder.message}
            />
          </label>
          <button className="primary-action" onClick={submitClassReminder} type="button">
            <Send size={17} />
            Create class notifications
          </button>
        </div>
      </div>

      <div className="panel form-panel">
        <PanelTitle title="Announcement notifications" />
        <div className="form-grid">
          <label>
            <span>Audience</span>
            <select
              onChange={(event) =>
                setAnnouncement((current) => ({
                  ...current,
                  audience: event.target.value,
                }))
              }
              value={announcement.audience}
            >
              <option value="all_students">All active students</option>
              <option value="class">Specific class</option>
              <option value="students">Selected students</option>
            </select>
          </label>
          {announcement.audience === "class" ? (
            <label>
              <span>Class</span>
              <select
                onChange={(event) =>
                  setAnnouncement((current) => ({
                    ...current,
                    class_id: event.target.value,
                  }))
                }
                value={announcement.class_id}
              >
                <option value="">Select class</option>
                {activeClasses.map((danceClass) => (
                  <option key={danceClass.id} value={danceClass.id}>
                    {danceClass.name}
                  </option>
                ))}
              </select>
            </label>
          ) : null}
          {announcement.audience === "students" ? (
            <label className="wide-field">
              <span>Students</span>
              <select
                multiple
                onChange={(event) =>
                  setAnnouncement((current) => ({
                    ...current,
                    student_ids: Array.from(event.target.selectedOptions).map(
                      (item) => item.value,
                    ),
                  }))
                }
                size={Math.min(Math.max(activeStudents.length, 4), 9)}
                value={announcement.student_ids}
              >
                {activeStudents.map((student) => (
                  <option key={student.id} value={student.id}>
                    {displayStudent(student)}
                  </option>
                ))}
              </select>
            </label>
          ) : null}
          <label>
            <span>Type</span>
            <select
              onChange={(event) =>
                setAnnouncement((current) => ({
                  ...current,
                  category: event.target.value,
                }))
              }
              value={announcement.category}
            >
              <option value="general">General instruction</option>
              <option value="schedule">Class schedule</option>
              <option value="payment">Payment reminder</option>
              <option value="class_reminder">Class reminder</option>
              <option value="cancellation">Cancellation</option>
            </select>
          </label>
          <label>
            <span>Schedule send time</span>
            <input
              onChange={(event) =>
                setAnnouncement((current) => ({
                  ...current,
                  scheduled_for: event.target.value,
                }))
              }
              type="datetime-local"
              value={announcement.scheduled_for}
            />
          </label>
          <ChannelPicker
            channels={announcement.channels}
            onChange={(value, checked) =>
              setAnnouncement((current) => ({
                ...current,
                channels: updateChannels(current.channels, value, checked),
              }))
            }
          />
          <label className="wide-field">
            <span>Subject</span>
            <input
              onChange={(event) =>
                setAnnouncement((current) => ({
                  ...current,
                  subject: event.target.value,
                }))
              }
              value={announcement.subject}
            />
          </label>
          <label className="wide-field">
            <span>Message</span>
            <textarea
              onChange={(event) =>
                setAnnouncement((current) => ({
                  ...current,
                  message: event.target.value,
                }))
              }
              rows={4}
              value={announcement.message}
            />
          </label>
          <button className="primary-action" onClick={submitAnnouncement} type="button">
            <Send size={17} />
            Create announcement notifications
          </button>
        </div>
      </div>

      <div className="panel wide-panel">
        <PanelTitle title="Reminder outbox" />
        <ResponsiveTable
          columns={[
            ["Channel", (row: CommunicationReminder) => row.channel],
            ["Recipient", (row: CommunicationReminder) => row.recipient],
            ["Subject", (row: CommunicationReminder) => row.subject],
            ["Status", (row: CommunicationReminder) => reminderStatusLabel(row.status)],
            [
              "Send",
              (row: CommunicationReminder) => {
                const href = notificationHref(row);
                return href ? (
                  <a href={href} rel="noreferrer" target="_blank">
                    Open
                  </a>
                ) : (
                  "Unavailable"
                );
              },
            ],
          ]}
          extraAction={(row: CommunicationReminder) =>
            row.status === "ready_to_send" ? (
              <button className="icon-text-action" onClick={() => markSent(row)} type="button">
                <CheckCheck size={15} />
                Mark sent
              </button>
            ) : null
          }
          records={props.reminders}
        />
      </div>
    </section>
  );
}

function ChannelPicker({
  channels,
  onChange,
}: {
  channels: string[];
  onChange: (value: string, checked: boolean) => void;
}) {
  return (
    <div className="checkbox-row wide-field">
      {[
        ["email", "Email"],
        ["whatsapp", "WhatsApp"],
      ].map(([value, label]) => (
        <label key={value}>
          <input
            checked={channels.includes(value)}
            onChange={(event) => onChange(value, event.target.checked)}
            type="checkbox"
          />
          <span>{label}</span>
        </label>
      ))}
    </div>
  );
}

type CommonScreenProps = {
  attendanceRecords: AttendanceRecord[];
  classes: ClassRecord[];
  consentForms: ConsentForm[];
  danceOptions: DanceOption[];
  enquiries: ClassEnquiry[];
  gradeVideos: GradeVideo[];
  onChange: () => Promise<void>;
  paymentOptions: PaymentOption[];
  paymentPeriods: PaymentPeriod[];
  programs: Program[];
  setMessage: (message: string) => void;
  studentPayments: StudentPayment[];
  students: Student[];
  teachers: Teacher[];
  reminders: CommunicationReminder[];
};

type FieldConfig = {
  label: string;
  name: string;
  options?: Array<[string, string]>;
  required?: boolean;
  type?: string;
};

function CrudScreen<T extends { id: string; status?: string }>(
  props: CommonScreenProps & {
    archivePath?: (id: string) => string;
    columns: [string, (record: T) => ReactNode][];
    createPath: string;
    extraAction?: (record: T) => ReactNode;
    fields: FieldConfig[];
    records: T[];
    title: string;
    updatePath?: (id: string) => string;
  },
) {
  const [form, setForm] = useState<Record<string, string>>({});
  const [editingId, setEditingId] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  async function submit() {
    setIsSaving(true);
    props.setMessage("");
    try {
      const payload = Object.fromEntries(
        Object.entries(form).filter(([, value]) => value !== ""),
      );
      if (editingId && props.updatePath) {
        await apiPatch(props.updatePath(editingId), payload);
      } else {
        await apiPost(props.createPath, payload);
      }
      setForm({});
      setEditingId(null);
      await props.onChange();
      props.setMessage(`${props.title} updated.`);
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    } finally {
      setIsSaving(false);
    }
  }

  async function archive(id: string) {
    if (!props.archivePath) return;
    props.setMessage("");
    try {
      await apiPost(props.archivePath(id), {});
      await props.onChange();
      props.setMessage(`${props.title} archived.`);
    } catch (caught) {
      props.setMessage(getApiErrorMessage(caught));
    }
  }

  function edit(record: T) {
    const nextForm = Object.fromEntries(
      props.fields.map((field) => [
        field.name,
        String((record as Record<string, unknown>)[field.name] ?? ""),
      ]),
    );
    setEditingId(record.id);
    setForm(nextForm);
  }

  return (
    <section className="management-layout">
      <div className="panel">
        <PanelTitle title={props.title} />
        <ResponsiveTable
          archive={props.archivePath ? archive : undefined}
          columns={props.columns}
          edit={props.updatePath ? edit : undefined}
          extraAction={props.extraAction}
          records={props.records}
        />
      </div>
      <div className="panel form-panel">
        <PanelTitle
          title={`${editingId ? "Edit" : "Create"} ${props.title.toLowerCase()}`}
        />
        <div className="form-grid">
          {props.fields.map((field) => (
            <label key={field.name}>
              <span>{field.label}</span>
              {field.options ? (
                <select
                  onChange={(event) =>
                    setForm((current) => ({ ...current, [field.name]: event.target.value }))
                  }
                  required={field.required}
                  value={form[field.name] ?? ""}
                >
                  <option value="">Select</option>
                  {field.options.map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  onChange={(event) =>
                    setForm((current) => ({ ...current, [field.name]: event.target.value }))
                  }
                  required={field.required}
                  type={field.type ?? "text"}
                  value={form[field.name] ?? ""}
                />
              )}
            </label>
          ))}
          <button
            className="primary-action"
            disabled={isSaving}
            onClick={submit}
            type="button"
          >
            {editingId ? <Save size={17} /> : <Plus size={17} />}
            {isSaving ? "Saving" : editingId ? "Save changes" : "Create"}
          </button>
          {editingId ? (
            <button
              className="secondary-action"
              onClick={() => {
                setEditingId(null);
                setForm({});
              }}
              type="button"
            >
              <X size={17} />
              Cancel edit
            </button>
          ) : null}
        </div>
      </div>
    </section>
  );
}

function ResponsiveTable<T extends { id: string; status?: string }>(props: {
  archive?: (id: string) => Promise<void>;
  columns: [string, (record: T) => ReactNode][];
  edit?: (record: T) => void;
  extraAction?: (record: T) => ReactNode;
  records: T[];
}) {
  if (props.records.length === 0) {
    return <div className="empty-state">No records yet.</div>;
  }
  return (
    <div className="table-shell">
      <table>
        <thead>
          <tr>
            {props.columns.map(([label]) => (
              <th key={label}>{label}</th>
            ))}
            {props.archive || props.edit || props.extraAction ? <th>Actions</th> : null}
          </tr>
        </thead>
        <tbody>
          {props.records.map((record) => (
            <tr key={record.id}>
              {props.columns.map(([label, render]) => (
                <td data-label={label} key={label}>
                  {render(record)}
                </td>
              ))}
              {props.archive || props.edit || props.extraAction ? (
                <td data-label="Actions">
                  {props.extraAction ? props.extraAction(record) : null}
                  {props.edit ? (
                    <button
                      className="icon-text-action"
                      onClick={() => props.edit?.(record)}
                      type="button"
                    >
                      <Save size={15} />
                      Edit
                    </button>
                  ) : null}
                  {props.archive && record.status === "archived" ? (
                    <span className="status-badge">Archived</span>
                  ) : null}
                  {props.archive && record.status !== "archived" ? (
                    <button
                      className="icon-text-action"
                      onClick={() => void props.archive?.(record.id)}
                      type="button"
                    >
                      <Archive size={15} />
                      Archive
                    </button>
                  ) : null}
                </td>
              ) : null}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function MetricCard(props: {
  action: () => void;
  label: string;
  tone: "aqua" | "coral" | "gold" | "violet";
  value: number;
}) {
  return (
    <button className={`metric-card ${props.tone}`} onClick={props.action} type="button">
      <span>{props.label}</span>
      <strong>{props.value}</strong>
    </button>
  );
}

function PanelTitle({ title }: { title: string }) {
  return (
    <div className="panel-title">
      <h3>{title}</h3>
      <Save size={16} aria-hidden="true" />
    </div>
  );
}

function StatusPill({ label, value }: { label: string; value: number }) {
  return (
    <div className="status-pill">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function SkeletonDashboard() {
  return (
    <div className="screen-stack">
      <section className="metric-grid">
        {[0, 1, 2, 3].map((item) => (
          <div className="metric-card loading" key={item} />
        ))}
      </section>
    </div>
  );
}

function displayStudent(student: Student | undefined) {
  if (!student) return "Unknown";
  return [student.preferred_name, student.first_name, student.last_name]
    .filter(Boolean)
    .join(" ");
}

type QueuedMessages = {
  created_count: number;
  email_delivery_enabled: boolean;
  skipped_count: number;
};

function queuedMessage(response: QueuedMessages) {
  const email = response.email_delivery_enabled
    ? "Emails go out automatically within a minute, or at the scheduled time."
    : "Email sending is not set up yet, so emails stay in the outbox until you send them with Open.";
  const skipped = response.skipped_count
    ? ` ${response.skipped_count} student(s) have no contact details for the chosen channels.`
    : "";
  return `Queued ${response.created_count} message(s). ${email} WhatsApp messages: Open each one in the outbox, send it, then select Mark sent.${skipped}`;
}

// datetime-local gives local time without a zone; send UTC so British Summer Time is kept.
function toUtc(localDateTime: string) {
  return localDateTime ? new Date(localDateTime).toISOString() : null;
}

function notificationHref(reminder: CommunicationReminder) {
  const message = `${reminder.subject}\n\n${reminder.message}`;
  if (reminder.channel === "email") {
    return `mailto:${reminder.recipient}?subject=${encodeURIComponent(reminder.subject)}&body=${encodeURIComponent(reminder.message)}`;
  }
  if (reminder.channel === "whatsapp") {
    const phone = whatsAppNumber(reminder.recipient);
    if (!phone) return "";
    return `https://wa.me/${phone}?text=${encodeURIComponent(message)}`;
  }
  return "";
}

function isActive(record: { status: string }) {
  return record.status === "active";
}

function option(value: string, label: string): [string, string] {
  return [value, label];
}
