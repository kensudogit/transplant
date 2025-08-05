/**
 * アプリケーション定数
 * 
 * 移植管理システムで使用される定数定義
 */

/**
 * 血液型定数
 */
export const BLOOD_TYPES = {
  A_POSITIVE: 'A+',
  A_NEGATIVE: 'A-',
  B_POSITIVE: 'B+',
  B_NEGATIVE: 'B-',
  AB_POSITIVE: 'AB+',
  AB_NEGATIVE: 'AB-',
  O_POSITIVE: 'O+',
  O_NEGATIVE: 'O-',
} as const;

export type BloodType = typeof BLOOD_TYPES[keyof typeof BLOOD_TYPES];

/**
 * 血液型ラベル
 */
export const BLOOD_TYPE_LABELS: Record<BloodType, string> = {
  [BLOOD_TYPES.A_POSITIVE]: 'A型（Rh+）',
  [BLOOD_TYPES.A_NEGATIVE]: 'A型（Rh-）',
  [BLOOD_TYPES.B_POSITIVE]: 'B型（Rh+）',
  [BLOOD_TYPES.B_NEGATIVE]: 'B型（Rh-）',
  [BLOOD_TYPES.AB_POSITIVE]: 'AB型（Rh+）',
  [BLOOD_TYPES.AB_NEGATIVE]: 'AB型（Rh-）',
  [BLOOD_TYPES.O_POSITIVE]: 'O型（Rh+）',
  [BLOOD_TYPES.O_NEGATIVE]: 'O型（Rh-）',
};

/**
 * 臓器タイプ定数
 */
export const ORGAN_TYPES = {
  KIDNEY: 'KIDNEY',
  LIVER: 'LIVER',
  HEART: 'HEART',
  LUNG: 'LUNG',
  PANCREAS: 'PANCREAS',
  INTESTINE: 'INTESTINE',
} as const;

export type OrganType = typeof ORGAN_TYPES[keyof typeof ORGAN_TYPES];

/**
 * 臓器タイプラベル
 */
export const ORGAN_TYPE_LABELS: Record<OrganType, string> = {
  [ORGAN_TYPES.KIDNEY]: '腎臓',
  [ORGAN_TYPES.LIVER]: '肝臓',
  [ORGAN_TYPES.HEART]: '心臓',
  [ORGAN_TYPES.LUNG]: '肺',
  [ORGAN_TYPES.PANCREAS]: '膵臓',
  [ORGAN_TYPES.INTESTINE]: '小腸',
};

/**
 * 性別定数
 */
export const GENDERS = {
  MALE: 'M',
  FEMALE: 'F',
} as const;

export type Gender = typeof GENDERS[keyof typeof GENDERS];

/**
 * 性別ラベル
 */
export const GENDER_LABELS: Record<Gender, string> = {
  [GENDERS.MALE]: '男性',
  [GENDERS.FEMALE]: '女性',
};

/**
 * ステータス定数
 */
export const STATUSES = {
  ACTIVE: 'ACTIVE',
  INACTIVE: 'INACTIVE',
  PENDING: 'PENDING',
  COMPLETED: 'COMPLETED',
  CANCELLED: 'CANCELLED',
} as const;

export type Status = typeof STATUSES[keyof typeof STATUSES];

/**
 * ステータスラベル
 */
export const STATUS_LABELS: Record<Status, string> = {
  [STATUSES.ACTIVE]: 'アクティブ',
  [STATUSES.INACTIVE]: '非アクティブ',
  [STATUSES.PENDING]: '保留中',
  [STATUSES.COMPLETED]: '完了',
  [STATUSES.CANCELLED]: 'キャンセル',
};

/**
 * ステータスカラー
 */
export const STATUS_COLORS: Record<Status, string> = {
  [STATUSES.ACTIVE]: 'green',
  [STATUSES.INACTIVE]: 'gray',
  [STATUSES.PENDING]: 'yellow',
  [STATUSES.COMPLETED]: 'blue',
  [STATUSES.CANCELLED]: 'red',
};

/**
 * 優先度定数
 */
export const PRIORITY_LEVELS = {
  LOW: 1,
  MEDIUM: 2,
  HIGH: 3,
  URGENT: 4,
  CRITICAL: 5,
} as const;

export type PriorityLevel = typeof PRIORITY_LEVELS[keyof typeof PRIORITY_LEVELS];

/**
 * 優先度ラベル
 */
export const PRIORITY_LABELS: Record<PriorityLevel, string> = {
  [PRIORITY_LEVELS.LOW]: '低',
  [PRIORITY_LEVELS.MEDIUM]: '中',
  [PRIORITY_LEVELS.HIGH]: '高',
  [PRIORITY_LEVELS.URGENT]: '緊急',
  [PRIORITY_LEVELS.CRITICAL]: '最優先',
};

/**
 * 優先度カラー
 */
export const PRIORITY_COLORS: Record<PriorityLevel, string> = {
  [PRIORITY_LEVELS.LOW]: 'gray',
  [PRIORITY_LEVELS.MEDIUM]: 'blue',
  [PRIORITY_LEVELS.HIGH]: 'yellow',
  [PRIORITY_LEVELS.URGENT]: 'orange',
  [PRIORITY_LEVELS.CRITICAL]: 'red',
};

/**
 * 通知タイプ定数
 */
export const NOTIFICATION_TYPES = {
  EMAIL: 'EMAIL',
  SMS: 'SMS',
  SYSTEM: 'SYSTEM',
} as const;

export type NotificationType = typeof NOTIFICATION_TYPES[keyof typeof NOTIFICATION_TYPES];

/**
 * 通知タイプラベル
 */
export const NOTIFICATION_TYPE_LABELS: Record<NotificationType, string> = {
  [NOTIFICATION_TYPES.EMAIL]: 'メール',
  [NOTIFICATION_TYPES.SMS]: 'SMS',
  [NOTIFICATION_TYPES.SYSTEM]: 'システム',
};

/**
 * 通知ステータス定数
 */
export const NOTIFICATION_STATUSES = {
  PENDING: 'PENDING',
  SENT: 'SENT',
  FAILED: 'FAILED',
} as const;

export type NotificationStatus = typeof NOTIFICATION_STATUSES[keyof typeof NOTIFICATION_STATUSES];

/**
 * 通知ステータスラベル
 */
export const NOTIFICATION_STATUS_LABELS: Record<NotificationStatus, string> = {
  [NOTIFICATION_STATUSES.PENDING]: '送信待ち',
  [NOTIFICATION_STATUSES.SENT]: '送信済み',
  [NOTIFICATION_STATUSES.FAILED]: '送信失敗',
};

/**
 * レポートタイプ定数
 */
export const REPORT_TYPES = {
  PATIENT_STATS: 'PATIENT_STATS',
  ORGAN_STATS: 'ORGAN_STATS',
  COMPATIBILITY_STATS: 'COMPATIBILITY_STATS',
} as const;

export type ReportType = typeof REPORT_TYPES[keyof typeof REPORT_TYPES];

/**
 * レポートタイプラベル
 */
export const REPORT_TYPE_LABELS: Record<ReportType, string> = {
  [REPORT_TYPES.PATIENT_STATS]: '患者統計',
  [REPORT_TYPES.ORGAN_STATS]: '臓器統計',
  [REPORT_TYPES.COMPATIBILITY_STATS]: '適合性統計',
};

/**
 * レポート形式定数
 */
export const REPORT_FORMATS = {
  PDF: 'PDF',
  EXCEL: 'EXCEL',
  JSON: 'JSON',
} as const;

export type ReportFormat = typeof REPORT_FORMATS[keyof typeof REPORT_FORMATS];

/**
 * レポート形式ラベル
 */
export const REPORT_FORMAT_LABELS: Record<ReportFormat, string> = {
  [REPORT_FORMATS.PDF]: 'PDF',
  [REPORT_FORMATS.EXCEL]: 'Excel',
  [REPORT_FORMATS.JSON]: 'JSON',
};

/**
 * 適合性ステータス定数
 */
export const COMPATIBILITY_STATUSES = {
  PENDING: 'PENDING',
  MATCHED: 'MATCHED',
  REJECTED: 'REJECTED',
} as const;

export type CompatibilityStatus = typeof COMPATIBILITY_STATUSES[keyof typeof COMPATIBILITY_STATUSES];

/**
 * 適合性ステータスラベル
 */
export const COMPATIBILITY_STATUS_LABELS: Record<CompatibilityStatus, string> = {
  [COMPATIBILITY_STATUSES.PENDING]: '評価中',
  [COMPATIBILITY_STATUSES.MATCHED]: '適合',
  [COMPATIBILITY_STATUSES.REJECTED]: '不適合',
};

/**
 * 適合性ステータスカラー
 */
export const COMPATIBILITY_STATUS_COLORS: Record<CompatibilityStatus, string> = {
  [COMPATIBILITY_STATUSES.PENDING]: 'yellow',
  [COMPATIBILITY_STATUSES.MATCHED]: 'green',
  [COMPATIBILITY_STATUSES.REJECTED]: 'red',
};

/**
 * ページネーション定数
 */
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 20,
  PAGE_SIZE_OPTIONS: [10, 20, 50, 100],
  MAX_PAGE_SIZE: 100,
} as const;

/**
 * API定数
 */
export const API = {
  TIMEOUT: 10000,
  RETRY_ATTEMPTS: 3,
  RETRY_DELAY: 1000,
} as const;

/**
 * キャッシュ定数
 */
export const CACHE = {
  STALE_TIME: 5 * 60 * 1000, // 5分
  GC_TIME: 10 * 60 * 1000, // 10分
  STATS_STALE_TIME: 10 * 60 * 1000, // 10分
  STATS_GC_TIME: 30 * 60 * 1000, // 30分
} as const;

/**
 * バリデーション定数
 */
export const VALIDATION = {
  PATIENT_ID_MAX_LENGTH: 10,
  PATIENT_NAME_MAX_LENGTH: 50,
  PATIENT_AGE_MIN: 0,
  PATIENT_AGE_MAX: 150,
  PRIORITY_LEVEL_MIN: 1,
  PRIORITY_LEVEL_MAX: 5,
  MATCH_SCORE_MIN: 0,
  MATCH_SCORE_MAX: 100,
} as const;

/**
 * 日付フォーマット定数
 */
export const DATE_FORMATS = {
  DISPLAY: 'yyyy/MM/dd',
  API: 'yyyy-MM-dd',
  DATETIME: 'yyyy/MM/dd HH:mm:ss',
  API_DATETIME: 'yyyy-MM-dd\'T\'HH:mm:ss',
} as const;

/**
 * ルート定数
 */
export const ROUTES = {
  HOME: '/',
  PATIENTS: '/patients',
  PATIENT_DETAIL: '/patients/[id]',
  ORGANS: '/organs',
  ORGAN_DETAIL: '/organs/[id]',
  COMPATIBILITY: '/compatibility',
  REPORTS: '/reports',
  SETTINGS: '/settings',
  LOGIN: '/login',
  DASHBOARD: '/dashboard',
} as const;

/**
 * ローカルストレージキー定数
 */
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'auth_token',
  REFRESH_TOKEN: 'refresh_token',
  USER_PREFERENCES: 'user_preferences',
  PATIENT_STORE: 'patient-store',
  ORGAN_STORE: 'organ-store',
} as const;

/**
 * エラーメッセージ定数
 */
export const ERROR_MESSAGES = {
  NETWORK_ERROR: 'ネットワークエラーが発生しました',
  UNAUTHORIZED: '認証が必要です',
  FORBIDDEN: 'アクセスが拒否されました',
  NOT_FOUND: 'リソースが見つかりません',
  VALIDATION_ERROR: '入力内容に誤りがあります',
  SERVER_ERROR: 'サーバーエラーが発生しました',
  UNKNOWN_ERROR: '予期しないエラーが発生しました',
} as const;

/**
 * 成功メッセージ定数
 */
export const SUCCESS_MESSAGES = {
  CREATED: '正常に作成されました',
  UPDATED: '正常に更新されました',
  DELETED: '正常に削除されました',
  SAVED: '正常に保存されました',
  SENT: '正常に送信されました',
} as const; 