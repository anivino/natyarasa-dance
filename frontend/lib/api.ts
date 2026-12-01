export type AdminProfile = {
  display_name: string;
  email: string;
  id: string;
};

export type SchoolSummary = {
  active_class_count: number;
  active_program_count: number;
  active_student_count: number;
};

export type PaymentSummary = {
  overdue_count: number;
  paid_count: number;
  pending_count: number;
  total_count: number;
};

export type Student = {
  assignments?: Array<{
    class_id: string | null;
    id: string;
    program_id: string | null;
    status: string;
  }>;
  archived_at: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  first_name: string | null;
  guardian_name: string | null;
  id: string;
  last_name: string | null;
  preferred_name: string | null;
  status: string;
};

export type StudentPortalProfile = {
  assignments: Array<{
    class_id: string | null;
    dance_class?: { id: string; name: string; status: string } | null;
    id: string;
    program?: { id: string; status: string; title: string } | null;
    program_id: string | null;
    status: string;
  }>;
  contact_email: string | null;
  contact_phone: string | null;
  first_name: string | null;
  guardian_name: string | null;
  id: string;
  last_name: string | null;
  portal_enabled: boolean;
  preferred_name: string | null;
  status: string;
};

export type StudentPortalPayment = {
  amount_due: string | null;
  amount_paid: string | null;
  balance_due: string;
  currency: string;
  due_date: string | null;
  id: string;
  option_name: string | null;
  paid_on: string | null;
  period_label: string | null;
  period_type: string | null;
  status: string;
};

export type StudentPortalPayments = {
  payments: StudentPortalPayment[];
  total_due: string;
  total_outstanding: string;
  total_paid: string;
};

export type StudentPortalAttendanceRecord = {
  class_id: string;
  class_name: string | null;
  id: string;
  notes: string | null;
  session_date: string;
  status: string;
  term: string;
};

export type StudentPortalAttendance = {
  attendance_records: StudentPortalAttendanceRecord[];
  attended_count: number;
  missed_count: number;
};

export type Teacher = {
  archived_at: string | null;
  bio: string | null;
  display_name: string | null;
  email: string | null;
  first_name: string;
  id: string;
  last_name: string | null;
  phone: string | null;
  specialities: string | null;
  status: string;
};

export type ClassEnquiry = {
  contact_email: string | null;
  contact_phone: string | null;
  created_at: string;
  guardian_name: string | null;
  id: string;
  interested_class: string | null;
  message: string | null;
  status: string;
  student_age: string | null;
  student_name: string;
};

export type GradeVideo = {
  archived_at: string | null;
  description: string | null;
  grade: string;
  id: string;
  status: string;
  title: string;
  video_url: string;
};

export type ConsentForm = {
  class_id: string | null;
  delivery_methods: string;
  form_type: string;
  id: string;
  recipient_email: string | null;
  recipient_phone: string | null;
  sent_at: string | null;
  signed_at: string | null;
  status: string;
  student_id: string;
};

export type CommunicationReminder = {
  channel: string;
  enquiry_id: string | null;
  id: string;
  message: string;
  recipient: string;
  scheduled_for: string | null;
  sent_at: string | null;
  status: string;
  student_id: string | null;
  subject: string;
};

export type Program = {
  age_group: string | null;
  description: string | null;
  id: string;
  level: string | null;
  status: string;
  title: string;
};

export type DanceOption = {
  description: string | null;
  id: string;
  name: string;
  status: string;
};

export type ClassRecord = {
  dance_option_id: string | null;
  id: string;
  name: string;
  program_id: string | null;
  schedule_label: string;
  status: string;
};

export type PaymentOption = {
  description: string | null;
  id: string;
  name: string;
  status: string;
};

export type PaymentPeriod = {
  end_date: string | null;
  id: string;
  label: string;
  period_type: string;
  start_date: string | null;
  status: string;
};

export type PaymentChange = {
  changed_by: string | null;
  changes: Record<string, [string | null, string | null]>;
  created_at: string;
  id: string;
};

export type StudentPayment = {
  changes?: PaymentChange[];
  amount_due: string | null;
  amount_paid: string | null;
  currency: string;
  id: string;
  paid_on: string | null;
  payment_option_id: string | null;
  payment_period_id: string;
  status: string;
  student_id: string;
};

export type AttendanceRecord = {
  class_id: string;
  id: string;
  notes: string | null;
  session_date: string;
  status: string;
  student_id: string;
};

export type StudentChoice = { id: string; name: string };

type ApiErrorBody = {
  detail?: {
    error?: {
      code?: string;
      message?: string;
      students?: StudentChoice[];
    };
  };
};

export async function apiGet<T>(path: string): Promise<T> {
  return request<T>(path, { method: "GET" });
}

export async function apiPost<T = unknown>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    body: JSON.stringify(body),
    method: "POST",
  });
}

export async function apiPatch<T = unknown>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    body: JSON.stringify(body),
    method: "PATCH",
  });
}

export function getApiErrorMessage(error: unknown): string {
  if (error instanceof Error) return error.message;
  return "Something went wrong.";
}

async function request<T>(path: string, init: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...init.headers,
    },
  });

  if (!response.ok) {
    let message = "Request failed.";
    let students: StudentChoice[] | undefined;
    try {
      const body = (await response.json()) as ApiErrorBody;
      message = body.detail?.error?.message ?? message;
      students = body.detail?.error?.students;
    } catch {
      message = response.statusText || message;
    }
    throw Object.assign(new Error(message), { students });
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}
