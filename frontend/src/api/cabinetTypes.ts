/**
 * Типы данных API для кабинетов ролей StudyHub.
 */
import type { CourseDelivery, UserRole } from "./types";

export type GroupStatus = "draft" | "recruiting" | "active" | "finished" | "cancelled";
export type GroupStudentStatus = "active" | "transferred" | "completed" | "dropped";
export type LessonStatus = "planned" | "held" | "cancelled_by_school" | "cancelled_by_teacher";
export type AttendanceStatus = "present" | "late" | "absent" | "excused" | "makeup_attended";
export type MakeupStatus = "booked" | "attended" | "missed" | "cancelled";
export type InvoiceStatus = "unpaid" | "paid" | "cancelled" | "refunded";
export type PaymentMethod = "cash" | "card_terminal" | "bank_transfer" | "other";
export type AccrualStatus = "accrued" | "approved" | "paid" | "reversed";
export type PayrollPeriodStatus = "open" | "closed" | "paid";
export type LeadStatus = "new" | "contacted" | "trial" | "accepted" | "rejected" | "lost";
export type ModerationStatus = "pending" | "approved" | "rejected";
export type ModerationDecision = "approve" | "reject";
export type GuardianLinkStatus = "pending" | "active" | "revoked";
export type StaffAccessLevel = "view" | "manage";
export type MaterialType = "text" | "link" | "file";
export type SubmissionStatus = "submitted" | "graded";
export type QuizStatus = "draft" | "published" | "archived";
export type QuestionType = "single_choice" | "multiple_choice" | "short_text";

export interface AdminUser {
  id: string;
  email: string;
  role: UserRole;
  full_name: string;
  locale: string;
  is_active: boolean;
  has_all_branches: boolean;
  mfa_enabled: boolean;
  created_at: string;
}

export interface AdminUserList {
  items: AdminUser[];
  total: number;
  page: number;
  page_size: number;
}

export interface AdminUserCreatePayload {
  email: string;
  password: string;
  full_name: string;
  role: UserRole;
  branch_id?: string | null;
  access_level?: StaffAccessLevel;
  is_remote?: boolean;
}

export interface AdminUserUpdatePayload {
  full_name?: string | null;
  role?: UserRole | null;
  is_active?: boolean | null;
  password?: string | null;
}

export interface Branch {
  id: string;
  name: string;
  city: string | null;
  address: string | null;
  phone: string | null;
  email: string | null;
  timezone: string;
  currency: string;
  is_online: boolean;
  is_public: boolean;
  closes_at: string | null;
  is_closed: boolean;
  created_at: string;
  updated_at: string;
}

export interface BranchCreatePayload {
  name: string;
  city?: string | null;
  address?: string | null;
  phone?: string | null;
  email?: string | null;
  timezone: string;
  currency: string;
  is_online: boolean;
  is_public: boolean;
}

export interface GuardianLink {
  id: string;
  guardian_id: string;
  guardian_full_name: string;
  student_id: string;
  student_full_name: string;
  relation: string;
  status: GuardianLinkStatus;
  confirmed_at: string | null;
  created_at: string;
}

export interface TeacherRate {
  id: string;
  teacher_id: string;
  course_id: string | null;
  amount_minor: number;
  currency: string;
  valid_from: string;
  valid_to: string | null;
}

export interface TeacherRateCreatePayload {
  course_id?: string | null;
  amount_minor: number;
  currency: string;
  valid_from?: string | null;
  valid_to?: string | null;
}

export interface PayrollAccrual {
  id: string;
  recipient_id: string;
  recipient_type: string;
  branch_id: string;
  source_type: string;
  source_id: string;
  amount_minor: number;
  currency: string;
  status: AccrualStatus;
  payroll_period_id: string | null;
  created_at: string;
}

export interface PayrollPeriod {
  id: string;
  branch_id: string;
  period: string;
  status: PayrollPeriodStatus;
  closed_at: string | null;
  closed_by: string | null;
  created_at: string;
}

export interface Course {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  status: string;
  is_public: boolean;
  delivery: CourseDelivery;
  lesson_duration_minutes: number;
}

export interface GroupScheduleSlot {
  id: string;
  group_id: string;
  weekday: number;
  starts_local_time: string;
  duration_minutes: number;
  format: string;
  location: string | null;
  meeting_url: string | null;
}

export interface GroupTeacher {
  id: string;
  group_id: string;
  teacher_id: string;
  is_primary: boolean;
  assigned_at: string;
  unassigned_at: string | null;
}

export interface Group {
  id: string;
  course_id: string;
  branch_id: string;
  title: string;
  status: GroupStatus;
  start_date: string;
  end_date: string | null;
  capacity: number;
  rate_coefficient: string;
  plan_version: number | null;
  academic_head_id: string | null;
  is_public: boolean;
  cancellation_reason: string | null;
  created_at: string;
  updated_at: string;
  schedule_slots: GroupScheduleSlot[];
  teachers: GroupTeacher[];
}

export interface GroupCreatePayload {
  course_id: string;
  branch_id: string;
  title: string;
  start_date: string;
  end_date?: string | null;
  capacity: number;
  rate_coefficient?: string;
  academic_head_id?: string | null;
  is_public?: boolean;
}

export interface GroupStudent {
  id: string;
  group_id: string;
  student_id: string;
  status: GroupStudentStatus;
  joined_at: string;
  left_at: string | null;
}

export interface CalendarEvent {
  id: string;
  group_id: string;
  group_title: string;
  course_id: string;
  course_title: string;
  plan_item_id: string;
  topic_title: string;
  branch_id: string;
  branch_name: string;
  starts_at: string;
  ends_at: string;
  timezone: string;
  format: string;
  location: string | null;
  meeting_url: string | null;
  status: LessonStatus;
  is_rescheduled: boolean;
  cancellation_reason: string | null;
}

export interface Lesson {
  id: string;
  group_id: string;
  plan_item_id: string;
  plan_item_title: string;
  plan_item_position: number;
  teacher_id: string | null;
  starts_at: string;
  ends_at: string;
  status: LessonStatus;
  format: string;
  location: string | null;
  meeting_url: string | null;
  meeting_link_published_at: string | null;
  cancellation_reason: string | null;
  is_rescheduled: boolean;
  created_at: string;
  updated_at: string;
}

export interface AttendanceRecord {
  id: string;
  lesson_id: string;
  student_id: string;
  status: AttendanceStatus;
  comment: string | null;
  marked_by: string | null;
  marked_at: string;
  charged: boolean;
}

export interface AttendanceMarkPayload {
  student_id: string;
  status: AttendanceStatus;
  comment?: string | null;
}

export interface MakeupBooking {
  id: string;
  missed_attendance_id: string;
  missed_lesson_id: string;
  missed_group_id: string;
  missed_group_title: string;
  missed_topic_title: string;
  target_lesson_id: string;
  target_group_id: string;
  target_group_title: string;
  target_topic_title: string;
  target_starts_at: string;
  target_ends_at: string;
  student_id: string;
  status: MakeupStatus;
  created_at: string;
  updated_at: string;
  cancelled_at: string | null;
}

export interface Material {
  id: string;
  group_id: string;
  module_id: string | null;
  plan_item_id: string | null;
  type: MaterialType;
  title: string;
  content: string | null;
  original_filename: string | null;
  mime_type: string | null;
  size_bytes: number | null;
  created_by: string | null;
  created_via: string;
  created_at: string;
  updated_at: string;
}

export interface Assignment {
  id: string;
  group_id: string;
  plan_item_id: string | null;
  title: string;
  description: string | null;
  due_at: string;
  max_score: number;
  allow_late: boolean;
  created_by: string | null;
  created_via: string;
  created_at: string;
  updated_at: string;
}

export interface AssignmentCreatePayload {
  title: string;
  description?: string | null;
  plan_item_id?: string | null;
  due_at: string;
  max_score?: number;
  allow_late?: boolean;
}

export interface Submission {
  id: string;
  assignment_id: string;
  student_id: string;
  text_answer: string | null;
  original_filename: string | null;
  mime_type: string | null;
  size_bytes: number | null;
  status: SubmissionStatus;
  is_late: boolean;
  score: number | null;
  feedback: string | null;
  graded_by: string | null;
  graded_at: string | null;
  submitted_at: string;
  updated_at: string;
}

export interface Quiz {
  id: string;
  group_id: string;
  plan_item_id: string | null;
  title: string;
  description: string | null;
  time_limit_minutes: number | null;
  max_attempts: number;
  passing_score: number;
  shuffle_questions: boolean;
  available_from: string | null;
  available_until: string | null;
  status: QuizStatus;
  created_by: string | null;
  created_via: string;
  created_at: string;
  updated_at: string;
}

export interface QuizQuestion {
  id: string;
  quiz_id: string;
  type: QuestionType;
  text: string;
  options: string[] | null;
  correct_answer?: unknown;
  points: number;
  position: number;
}

export interface QuizDetail extends Quiz {
  questions: QuizQuestion[];
}

export interface QuizStudentQuestion {
  id: string;
  type: QuestionType;
  text: string;
  options: string[] | null;
  points: number;
  position: number;
}

export interface QuizAttemptStart {
  id: string;
  quiz_id: string;
  student_id: string;
  attempt_number: number;
  status: string;
  started_at: string;
  expires_at: string;
  completed_at: string | null;
  answers: Record<string, unknown>;
  score_percent: number | null;
  passed: boolean | null;
  questions: QuizStudentQuestion[];
}

export interface QuizAttemptResult {
  id: string;
  quiz_id: string;
  student_id: string;
  attempt_number: number;
  status: string;
  started_at: string;
  expires_at: string;
  completed_at: string | null;
  answers: Record<string, unknown>;
  score_percent: number | null;
  passed: boolean | null;
}

export interface Invoice {
  id: string;
  student_id: string;
  subscription_plan_id: string;
  branch_id: string;
  amount_minor: number;
  currency: string;
  status: InvoiceStatus;
  paid_amount_minor: number;
  due_at: string;
  issued_at: string;
  paid_at: string | null;
  created_by: string | null;
  created_at: string;
  updated_at: string;
}

export interface PaymentCreatePayload {
  amount_minor: number;
  method: PaymentMethod;
  paid_at?: string | null;
}

export interface Subscription {
  id: string;
  student_id: string;
  course_id: string;
  lessons_total: number;
  lessons_used: number;
  lessons_remaining: number;
  valid_until: string | null;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface LedgerEntry {
  id: string;
  subscription_id: string;
  type: string;
  lessons_delta: number;
  reference: string | null;
  created_by: string | null;
  created_at: string;
}

export interface BranchDebt {
  branch_id: string;
  branch_name: string;
  overdue_invoices_count: number;
  overdue_amount_minor: number;
  uncharged_attendances_count: number;
  debt_on_uncharged_attendance_enabled: boolean;
  currency: string;
}

export interface Lead {
  id: string;
  name: string;
  phone: string | null;
  email: string | null;
  source: string;
  course_id: string | null;
  branch_id: string | null;
  status: LeadStatus;
  assigned_manager_id: string | null;
  student_id: string | null;
  group_id: string | null;
  comment: string | null;
  created_via: string;
  anonymized_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface LeadCreatePayload {
  name: string;
  phone?: string | null;
  email?: string | null;
  source?: string;
  course_id?: string | null;
  branch_id?: string | null;
  comment?: string | null;
}

export interface LeadUpdatePayload {
  name?: string | null;
  phone?: string | null;
  email?: string | null;
  course_id?: string | null;
  branch_id?: string | null;
  comment?: string | null;
  status?: LeadStatus | null;
}

export interface Review {
  id: string;
  course_id: string;
  author_user_id: string | null;
  author_name: string;
  rating: number;
  text: string;
  status: ModerationStatus;
  is_public: boolean;
  moderated_by: string | null;
  moderated_at: string | null;
  moderation_reason: string | null;
  created_at: string;
  updated_at: string;
}

export interface TeacherRating {
  id: string;
  teacher_id: string;
  student_id: string;
  rating: number;
  comment: string | null;
  comment_status: ModerationStatus | null;
  comment_is_public: boolean;
  moderated_by: string | null;
  moderated_at: string | null;
  moderation_reason: string | null;
  created_at: string;
  updated_at: string;
}

export interface TeacherRatingSummary {
  teacher_id: string;
  ratings_count: number;
  average_rating: number | null;
  public_average_rating: number | null;
  enough_ratings: boolean;
  min_ratings_count: number;
  approved_comments: string[];
  ratings: TeacherRating[];
}

export interface ModerationQueue {
  reviews: Review[];
  teacher_ratings: TeacherRating[];
}

export interface TeacherProfile {
  id: string;
  user_id: string;
  display_name: string;
  bio: string | null;
  photo_key: string | null;
  is_public: boolean;
  published_by: string | null;
  published_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface TeacherProfileUpdatePayload {
  display_name?: string | null;
  bio?: string | null;
  photo_key?: string | null;
}

export interface AnalyticsPeriodInfo {
  from_date: string;
  to_date: string;
  timezone: string;
}

export interface AttendanceStats {
  total_marks: number;
  present: number;
  late: number;
  absent: number;
  excused: number;
  makeup_attended: number;
  attended: number;
  attendance_rate_percent: number | null;
}

export interface RevenueStats {
  currency: string;
  invoiced_minor: number;
  invoices_count: number;
  payments_minor: number;
  payments_count: number;
  refunds_minor: number;
  net_payments_minor: number;
}

export interface DebtStats {
  currency: string;
  overdue_invoices_count: number;
  overdue_amount_minor: number;
  uncharged_attendances_count: number;
  debt_on_uncharged_attendance_enabled: boolean;
}

export interface LeadConversionStats {
  leads_total: number;
  leads_accepted: number;
  conversion_percent: number | null;
}

export interface OverviewAnalytics {
  period: AnalyticsPeriodInfo;
  branches_total: number;
  groups_total: number;
  active_groups_total: number;
  capacity_total: number;
  active_students_total: number;
  occupancy_percent: number | null;
  attendance: AttendanceStats;
  revenue_by_currency: RevenueStats[];
  debts_by_currency: DebtStats[];
  leads: LeadConversionStats;
  teacher_rating_average: number | null;
  teacher_ratings_count: number;
}

export interface TeacherAccrualSummary {
  currency: string;
  amount_minor: number;
  count: number;
}

export interface TeacherAnalytics {
  teacher_id: string;
  period: AnalyticsPeriodInfo;
  lessons_total: number;
  lessons_held: number;
  teaching_hours: number;
  active_groups_total: number;
  attendance: AttendanceStats;
  accruals_count: number;
  accruals_total_minor: number;
  accruals_by_currency: TeacherAccrualSummary[];
  rating_average: number | null;
  ratings_count: number;
}
