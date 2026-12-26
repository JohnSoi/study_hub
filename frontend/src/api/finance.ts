/**
 * API-функции финансов, ставок и выплатных периодов StudyHub.
 */
import { apiClient } from "./client";
import type {
  BranchDebt,
  Invoice,
  InvoiceStatus,
  LedgerEntry,
  PaymentCreatePayload,
  PayrollAccrual,
  PayrollPeriod,
  Subscription,
  TeacherRate,
  TeacherRateCreatePayload,
} from "./cabinetTypes";

/**
 * Загружает ставки преподавателя.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Список ставок преподавателя.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступно администратору, директору и самому преподавателю.
 * @example
 * const rates = await fetchTeacherRates(teacherId);
 */
export async function fetchTeacherRates(teacherId: string): Promise<TeacherRate[]> {
  const response = await apiClient.get<TeacherRate[]>(`/teachers/${teacherId}/rates`);
  return response.data;
}

/**
 * Создаёт ставку преподавателя.
 *
 * @param teacherId - UUID преподавателя.
 * @param payload - Сумма, валюта, курс и период действия.
 * @returns Созданная ставка.
 * @throws AxiosError При ошибке валидации или недостатке прав администратора.
 * @remarks Создавать и изменять ставки может только администратор.
 * @example
 * const rate = await createTeacherRate(teacherId, { amount_minor: 100000, currency: "RUB" });
 */
export async function createTeacherRate(
  teacherId: string,
  payload: TeacherRateCreatePayload,
): Promise<TeacherRate> {
  const response = await apiClient.post<TeacherRate>(`/teachers/${teacherId}/rates`, payload);
  return response.data;
}

/**
 * Загружает начисления ведомости в доступной области.
 *
 * @param params - Необязательные фильтры филиала, получателя, периода и статуса.
 * @returns Список начислений от новых к старым.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Администратор/директор видят филиалы, преподаватель/менеджер — только свои начисления.
 * @example
 * const accruals = await fetchPayrollAccruals();
 */
export async function fetchPayrollAccruals(params?: {
  branch_id?: string;
  recipient_id?: string;
  payroll_period_id?: string;
  status?: string;
}): Promise<PayrollAccrual[]> {
  const response = await apiClient.get<PayrollAccrual[]>("/payroll/accruals", { params });
  return response.data;
}

/**
 * Загружает выплатные периоды видимых филиалов.
 *
 * @param params - Необязательные фильтры филиала, месяца и статуса.
 * @returns Список выплатных периодов.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступно администратору и директору.
 * @example
 * const periods = await fetchPayrollPeriods({ period: "2027-01" });
 */
export async function fetchPayrollPeriods(params?: {
  branch_id?: string;
  period?: string;
  status?: string;
}): Promise<PayrollPeriod[]> {
  const response = await apiClient.get<PayrollPeriod[]>("/payroll/periods", { params });
  return response.data;
}

/**
 * Закрывает выплатной период.
 *
 * @param periodId - UUID выплатного периода.
 * @returns Закрытый период.
 * @throws AxiosError При повторном закрытии (`409`) или недостатке прав.
 * @remarks Переводит начисления периода в статус `approved`.
 * @example
 * const period = await closePayrollPeriod(periodId);
 */
export async function closePayrollPeriod(periodId: string): Promise<PayrollPeriod> {
  const response = await apiClient.post<PayrollPeriod>(`/payroll/periods/${periodId}/close`);
  return response.data;
}

/**
 * Загружает счета в доступной области.
 *
 * @param params - Необязательные фильтры студента, филиала и статуса.
 * @returns Список счетов от новых к старым.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Роли сотрудников и родителей/студентов получают разные области видимости.
 * @example
 * const invoices = await fetchInvoices({ status: "unpaid" });
 */
export async function fetchInvoices(params?: {
  student_id?: string;
  branch_id?: string;
  status?: InvoiceStatus;
}): Promise<Invoice[]> {
  const response = await apiClient.get<Invoice[]>("/invoices", { params });
  return response.data;
}

/**
 * Фиксирует платёж по счёту с идемпотентностью.
 *
 * @param invoiceId - UUID счёта.
 * @param payload - Сумма, метод и время оплаты.
 * @param idempotencyKey - Необязательный ключ идемпотентности.
 * @returns Созданный платёж.
 * @throws AxiosError При переплате, неверной сумме или недостатке прав.
 * @remarks При отсутствии ключа генерируется уникальный UUID запроса.
 * @example
 * const payment = await payInvoice(invoiceId, { amount_minor: 100000, method: "card_terminal" });
 */
export async function payInvoice(
  invoiceId: string,
  payload: PaymentCreatePayload,
  idempotencyKey?: string,
): Promise<unknown> {
  const key: string = idempotencyKey ?? crypto.randomUUID();
  const response = await apiClient.post<unknown>(`/invoices/${invoiceId}/payments`, payload, {
    headers: { "Idempotency-Key": key },
  });
  return response.data;
}

/**
 * Загружает отчёт по долгам видимых филиалов.
 *
 * @param branchId - Необязательный UUID филиала.
 * @returns Сводки долгов по филиалам.
 * @throws AxiosError При чужом филиале (`404`) или недостатке прав.
 * @remarks Доступно только администратору и директору.
 * @example
 * const debts = await fetchDebts();
 */
export async function fetchDebts(branchId?: string): Promise<BranchDebt[]> {
  const response = await apiClient.get<BranchDebt[]>("/reports/debts", {
    params: branchId === undefined ? undefined : { branch_id: branchId },
  });
  return response.data;
}

/**
 * Загружает абонементы студента.
 *
 * @param studentId - UUID студента.
 * @returns Список абонементов студента.
 * @throws AxiosError При ошибке API или недоступном студенте (`404`).
 * @remarks Доступно студенту, родителю, менеджеру его лидов, директору и администратору.
 * @example
 * const subscriptions = await fetchStudentSubscriptions(studentId);
 */
export async function fetchStudentSubscriptions(studentId: string): Promise<Subscription[]> {
  const response = await apiClient.get<Subscription[]>(`/students/${studentId}/subscriptions`);
  return response.data;
}

/**
 * Загружает журнал списаний по абонементам студента.
 *
 * @param studentId - UUID студента.
 * @returns Записи журнала от новых к старым.
 * @throws AxiosError При ошибке API или недоступном студенте (`404`).
 * @remarks Журнал append-only: исправления создают новые записи.
 * @example
 * const ledger = await fetchStudentLedger(studentId);
 */
export async function fetchStudentLedger(studentId: string): Promise<LedgerEntry[]> {
  const response = await apiClient.get<LedgerEntry[]>(`/students/${studentId}/ledger`);
  return response.data;
}
