"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  CalendarCheck,
  CreditCard,
  LogIn,
  LogOut,
  Save,
  UserRound,
} from "lucide-react";
import {
  StudentChoice,
  StudentPortalPayments,
  StudentPortalAttendance,
  StudentPortalProfile,
  apiGet,
  apiPatch,
  apiPost,
  getApiErrorMessage,
} from "@/lib/api";

export default function StudentPortalPage() {
  const [claimToken, setClaimToken] = useState("");
  // Siblings can share an email and password; then the parent picks who signs in.
  const [choices, setChoices] = useState<{
    credentials: Record<string, FormDataEntryValue>;
    students: StudentChoice[];
  } | null>(null);
  const [student, setStudent] = useState<StudentPortalProfile | null>(null);
  const [payments, setPayments] = useState<StudentPortalPayments | null>(null);
  const [attendance, setAttendance] = useState<StudentPortalAttendance | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function loadPortal() {
    setIsLoading(true);
    setError("");
    try {
      const profile = await apiGet<{ student: StudentPortalProfile }>("/student/me");
      setStudent(profile.student);
      const paymentData = await apiGet<StudentPortalPayments>("/student/payments");
      setPayments(paymentData);
      const attendanceData = await apiGet<StudentPortalAttendance>("/student/attendance");
      setAttendance(attendanceData);
    } catch {
      setStudent(null);
      setPayments(null);
      setAttendance(null);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    // The invite token is in the address bar, which only exists in the browser.
    const params = new URLSearchParams(window.location.search);
    // eslint-disable-next-line react-hooks/set-state-in-effect -- read once after hydration
    setClaimToken(params.get("token") ?? "");
    loadPortal();
  }, []);

  async function signIn(credentials: Record<string, FormDataEntryValue>) {
    setError("");
    setMessage("");
    setIsSubmitting(true);
    try {
      const profile = await apiPost<{ student: StudentPortalProfile }>(
        "/student/login",
        credentials,
      );
      setChoices(null);
      setStudent(profile.student);
      const paymentData = await apiGet<StudentPortalPayments>("/student/payments");
      setPayments(paymentData);
      const attendanceData = await apiGet<StudentPortalAttendance>("/student/attendance");
      setAttendance(attendanceData);
      return true;
    } catch (caught) {
      const students = (caught as { students?: StudentChoice[] }).students;
      if (students?.length) setChoices({ credentials, students });
      else setError(getApiErrorMessage(caught));
      return false;
    } finally {
      setIsSubmitting(false);
    }
  }

  async function submitAuth(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    if (await signIn(Object.fromEntries(new FormData(form).entries()))) form.reset();
  }

  async function claimInvite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);
    const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
    try {
      const profile = await apiPost<{ student: StudentPortalProfile }>(
        "/student/claim",
        { ...payload, token: claimToken },
      );
      setStudent(profile.student);
      const paymentData = await apiGet<StudentPortalPayments>("/student/payments");
      setPayments(paymentData);
      const attendanceData = await apiGet<StudentPortalAttendance>("/student/attendance");
      setAttendance(attendanceData);
      setClaimToken("");
      window.history.replaceState({}, "", "/student");
      event.currentTarget.reset();
    } catch (caught) {
      setError(getApiErrorMessage(caught));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function updateProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);
    const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
    try {
      const profile = await apiPatch<{ student: StudentPortalProfile }>("/student/me", payload);
      setStudent(profile.student);
      setMessage("Profile updated.");
    } catch (caught) {
      setError(getApiErrorMessage(caught));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function logout() {
    await apiPost("/student/logout", {});
    setStudent(null);
    setPayments(null);
    setAttendance(null);
  }

  if (isLoading) {
    return (
      <main className="student-portal-screen">
        <section className="student-portal-panel">Loading student portal</section>
      </main>
    );
  }

  return (
    <main className="student-portal-screen">
      <section className="student-portal-shell">
        <header className="student-portal-header">
          <div>
            <p className="eyebrow">Student Portal</p>
            <h1>Natyarasa students Portal</h1>
          </div>
          <div className="student-portal-actions">
            <Link className="secondary-action" href="/">
              <ArrowLeft size={16} />
              Home
            </Link>
            {student ? (
              <button className="ghost-action" onClick={logout} type="button">
                <LogOut size={16} />
                Sign out
              </button>
            ) : null}
          </div>
        </header>

        {student ? (
          <div className="student-portal-grid">
            <section className="student-portal-panel">
              <div className="panel-title">
                <div>
                  <p className="eyebrow">Profile</p>
                  <h2>{displayName(student)}</h2>
                </div>
                <UserRound size={22} />
              </div>
              <form className="student-profile-form" onSubmit={updateProfile}>
                <label>
                  <span>First name</span>
                  <input name="first_name" defaultValue={student.first_name ?? ""} />
                </label>
                <label>
                  <span>Last name</span>
                  <input name="last_name" defaultValue={student.last_name ?? ""} />
                </label>
                <label>
                  <span>Preferred name</span>
                  <input name="preferred_name" defaultValue={student.preferred_name ?? ""} />
                </label>
                <label>
                  <span>Email</span>
                  <input
                    name="contact_email"
                    type="email"
                    defaultValue={student.contact_email ?? ""}
                  />
                </label>
                <label>
                  <span>Phone</span>
                  <input name="contact_phone" defaultValue={student.contact_phone ?? ""} />
                </label>
                <label>
                  <span>Guardian</span>
                  <input name="guardian_name" defaultValue={student.guardian_name ?? ""} />
                </label>
                <button className="primary-action" disabled={isSubmitting} type="submit">
                  <Save size={16} />
                  {isSubmitting ? "Saving" : "Save profile"}
                </button>
              </form>
              {message ? <div className="alert">{message}</div> : null}
              {error ? <div className="alert error">{error}</div> : null}
            </section>

            <section className="student-portal-panel">
              <div className="panel-title">
                <div>
                  <p className="eyebrow">Payments</p>
                  <h2>Outstanding balance</h2>
                </div>
                <CreditCard size={22} />
              </div>
              <div className="student-payment-summary">
                <div>
                  <span>Total due</span>
                  <strong>{money(payments?.total_due)}</strong>
                </div>
                <div>
                  <span>Total paid</span>
                  <strong>{money(payments?.total_paid)}</strong>
                </div>
                <div className="warning">
                  <span>Outstanding</span>
                  <strong>{money(payments?.total_outstanding)}</strong>
                </div>
              </div>
              <div className="student-payment-list">
                {(payments?.payments ?? []).length ? (
                  payments?.payments.map((payment) => (
                    <article key={payment.id}>
                      <div>
                        <strong>{payment.period_label ?? "Payment period"}</strong>
                        <span>{payment.option_name ?? payment.period_type ?? "Payment"}</span>
                      </div>
                      <div>
                        <strong>{money(payment.balance_due)}</strong>
                        <span>{payment.status}</span>
                      </div>
                    </article>
                  ))
                ) : (
                  <div className="empty-state">
                    No payment records are assigned to your account yet.
                  </div>
                )}
              </div>
            </section>

            <section className="student-portal-panel">
              <div className="panel-title">
                <div>
                  <p className="eyebrow">Attendance</p>
                  <h2>Class attendance</h2>
                </div>
                <CalendarCheck size={22} />
              </div>
              <div className="student-payment-summary">
                <div>
                  <span>Classes attended</span>
                  <strong>{attendance?.attended_count ?? 0}</strong>
                </div>
                <div className="warning">
                  <span>Classes missed</span>
                  <strong>{attendance?.missed_count ?? 0}</strong>
                </div>
                <div>
                  <span>Total records</span>
                  <strong>{attendance?.attendance_records.length ?? 0}</strong>
                </div>
              </div>
              <div className="student-payment-list">
                {(attendance?.attendance_records ?? []).length ? (
                  attendance?.attendance_records.map((record) => (
                    <article key={record.id}>
                      <div>
                        <strong>{record.class_name ?? "Class"}</strong>
                        <span>
                          {record.session_date} · {record.term}
                        </span>
                      </div>
                      <div>
                        <strong>{record.status}</strong>
                        <span>{record.notes ?? "No notes"}</span>
                      </div>
                    </article>
                  ))
                ) : (
                  <div className="empty-state">
                    No attendance records are assigned to your account yet.
                  </div>
                )}
              </div>
            </section>
          </div>
        ) : claimToken ? (
          <section className="student-portal-panel auth-panel">
            <div className="portal-access-note">
              <p className="eyebrow">Invite-only access</p>
              <h2>Create your student portal password</h2>
              <p>
                This secure invite is only for an enrolled Natyarasa student. Set a
                password to activate your portal access.
              </p>
            </div>
            <form className="form-stack" onSubmit={claimInvite}>
              <label>
                <span>New password</span>
                <input name="password" required type="password" minLength={8} />
              </label>
              {error ? <div className="alert error">{error}</div> : null}
              <button className="primary-action" disabled={isSubmitting} type="submit">
                <LogIn size={16} />
                {isSubmitting ? "Please wait" : "Activate portal"}
              </button>
            </form>
          </section>
        ) : (
          <section className="student-portal-panel auth-panel">
            <div className="portal-access-note">
              <p className="eyebrow">Secure access</p>
              <h2>Existing students only</h2>
              <p>
                Student portal access is provided after joining Natyarasa. Please
                contact the school if you need your login enabled.
              </p>
            </div>
            {choices ? (
              <div className="form-stack">
                <p>This email and password belong to more than one student. Who is signing in?</p>
                {choices.students.map((choice) => (
                  <button
                    className="primary-action"
                    disabled={isSubmitting}
                    key={choice.id}
                    onClick={() => signIn({ ...choices.credentials, student_id: choice.id })}
                    type="button"
                  >
                    <LogIn size={16} />
                    Sign in as {choice.name}
                  </button>
                ))}
                {error ? <div className="alert error">{error}</div> : null}
                <button className="secondary-action" onClick={() => setChoices(null)} type="button">
                  Use a different email
                </button>
              </div>
            ) : (
            <form className="form-stack" onSubmit={submitAuth}>
              <label>
                <span>Email</span>
                <input name="email" required type="email" />
              </label>
              <label>
                <span>Password</span>
                <input name="password" required type="password" minLength={8} />
              </label>
              {error ? <div className="alert error">{error}</div> : null}
              <button className="primary-action" disabled={isSubmitting} type="submit">
                <LogIn size={16} />
                {isSubmitting ? "Please wait" : "Sign in"}
              </button>
            </form>
            )}
          </section>
        )}
      </section>
    </main>
  );
}

function displayName(student: StudentPortalProfile): string {
  return (
    student.preferred_name ||
    [student.first_name, student.last_name].filter(Boolean).join(" ") ||
    "Student"
  );
}

function money(value: string | null | undefined): string {
  const amount = Number(value ?? 0);
  return new Intl.NumberFormat("en-GB", {
    currency: "GBP",
    style: "currency",
  }).format(amount);
}
