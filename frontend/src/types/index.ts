/**
 * 患者関連の型定義
 * 
 * COBOLのPATIENT-RECORD構造に対応するTypeScript型定義
 */

/**
 * 患者情報インターフェース
 * 
 * @interface Patient
 * @property {string} patientId - 患者ID
 * @property {string} patientName - 患者名
 * @property {number} patientAge - 年齢
 * @property {'M' | 'F'} patientGender - 性別（M: 男性, F: 女性）
 * @property {string} bloodType - 血液型
 * @property {string} organNeeded - 必要な臓器
 * @property {number} priorityLevel - 優先度（1-5）
 * @property {string} registrationDate - 登録日
 * @property {string} status - ステータス
 * @property {string} [createdAt] - 作成日時
 * @property {string} [updatedAt] - 更新日時
 */
export interface Patient {
  patientId: string;
  patientName: string;
  patientAge: number;
  patientGender: 'M' | 'F';
  bloodType: string;
  organNeeded: string;
  priorityLevel: number;
  registrationDate: string;
  status: string;
  createdAt?: string;
  updatedAt?: string;
}

/**
 * 患者DTOインターフェース
 * 
 * APIリクエスト・レスポンス用のデータ転送オブジェクト
 * 
 * @interface PatientDto
 * @property {string} patientId - 患者ID
 * @property {string} patientName - 患者名
 * @property {number} patientAge - 年齢
 * @property {'M' | 'F'} patientGender - 性別
 * @property {string} bloodType - 血液型
 * @property {string} organNeeded - 必要な臓器
 * @property {number} priorityLevel - 優先度
 * @property {string} registrationDate - 登録日
 * @property {string} status - ステータス
 */
export interface PatientDto {
  patientId: string;
  patientName: string;
  patientAge: number;
  patientGender: 'M' | 'F';
  bloodType: string;
  organNeeded: string;
  priorityLevel: number;
  registrationDate: string;
  status: string;
}

/**
 * 臓器関連の型定義
 * 
 * COBOLのORGAN-RECORD構造に対応するTypeScript型定義
 */

/**
 * 臓器情報インターフェース
 * 
 * @interface Organ
 * @property {string} organId - 臓器ID
 * @property {string} donorId - ドナーID
 * @property {string} organType - 臓器タイプ
 * @property {string} bloodType - 血液型
 * @property {string} tissueType - 組織タイプ
 * @property {string} donationDate - 提供日
 * @property {string} expiryDate - 有効期限
 * @property {string} status - ステータス
 * @property {string} location - 保管場所
 * @property {number} matchScore - 適合スコア
 * @property {string} [createdAt] - 作成日時
 * @property {string} [updatedAt] - 更新日時
 */
export interface Organ {
  organId: string;
  donorId: string;
  organType: string;
  bloodType: string;
  tissueType: string;
  donationDate: string;
  expiryDate: string;
  status: string;
  location: string;
  matchScore: number;
  createdAt?: string;
  updatedAt?: string;
}

export interface OrganDto {
  organId: string;
  donorId: string;
  organType: string;
  bloodType: string;
  tissueType: string;
  donationDate: string;
  expiryDate: string;
  status: string;
  location: string;
  matchScore: number;
}

/**
 * 適合性チェック関連の型定義
 * 
 * 患者と臓器の適合性を評価するための型定義
 */

/**
 * 適合性チェックインターフェース
 * 
 * @interface CompatibilityCheck
 * @property {string} id - 適合性チェックID
 * @property {string} patientId - 患者ID
 * @property {string} organId - 臓器ID
 * @property {boolean} bloodTypeMatch - 血液型適合性
 * @property {boolean} tissueTypeMatch - 組織型適合性
 * @property {number} overallScore - 総合適合スコア
 * @property {'PENDING' | 'MATCHED' | 'REJECTED'} status - 適合性ステータス
 * @property {string} createdAt - 作成日時
 * @property {string} updatedAt - 更新日時
 */
export interface CompatibilityCheck {
  id: string;
  patientId: string;
  organId: string;
  bloodTypeMatch: boolean;
  tissueTypeMatch: boolean;
  overallScore: number;
  status: 'PENDING' | 'MATCHED' | 'REJECTED';
  createdAt: string;
  updatedAt: string;
}

/**
 * 通知関連の型定義
 * 
 * システム通知を管理するための型定義
 */

/**
 * 通知インターフェース
 * 
 * @interface Notification
 * @property {string} id - 通知ID
 * @property {'EMAIL' | 'SMS' | 'SYSTEM'} type - 通知タイプ
 * @property {string} recipient - 受信者
 * @property {string} subject - 件名
 * @property {string} message - メッセージ内容
 * @property {'PENDING' | 'SENT' | 'FAILED'} status - 送信ステータス
 * @property {string} [sentAt] - 送信日時
 * @property {string} createdAt - 作成日時
 */
export interface Notification {
  id: string;
  type: 'EMAIL' | 'SMS' | 'SYSTEM';
  recipient: string;
  subject: string;
  message: string;
  status: 'PENDING' | 'SENT' | 'FAILED';
  sentAt?: string;
  createdAt: string;
}

/**
 * レポート関連の型定義
 * 
 * システムレポートを管理するための型定義
 */

/**
 * レポートインターフェース
 * 
 * @interface Report
 * @property {string} id - レポートID
 * @property {'PATIENT_STATS' | 'ORGAN_STATS' | 'COMPATIBILITY_STATS'} type - レポートタイプ
 * @property {string} title - レポートタイトル
 * @property {any} data - レポートデータ
 * @property {string} generatedAt - 生成日時
 * @property {'PDF' | 'EXCEL' | 'JSON'} format - レポート形式
 */
export interface Report {
  id: string;
  type: 'PATIENT_STATS' | 'ORGAN_STATS' | 'COMPATIBILITY_STATS';
  title: string;
  data: any;
  generatedAt: string;
  format: 'PDF' | 'EXCEL' | 'JSON';
}

/**
 * API レスポンスの型定義
 * 
 * 統一されたAPIレスポンス形式を定義
 */

/**
 * 汎用APIレスポンスインターフェース
 * 
 * @template T - レスポンスデータの型
 * @interface ApiResponse
 * @property {T} data - レスポンスデータ
 * @property {string} message - レスポンスメッセージ
 * @property {boolean} success - 成功フラグ
 * @property {string} timestamp - タイムスタンプ
 */
export interface ApiResponse<T> {
  data: T;
  message: string;
  success: boolean;
  timestamp: string;
}

export interface PaginatedResponse<T> {
  content: T[];
  totalElements: number;
  totalPages: number;
  size: number;
  number: number;
  first: boolean;
  last: boolean;
}

// 検索・フィルター関連の型定義
export interface SearchParams {
  page?: number;
  size?: number;
  sort?: string;
  direction?: 'ASC' | 'DESC';
}

export interface PatientSearchParams extends SearchParams {
  patientName?: string;
  bloodType?: string;
  organNeeded?: string;
  status?: string;
  minAge?: number;
  maxAge?: number;
  minPriority?: number;
  maxPriority?: number;
}

export interface OrganSearchParams extends SearchParams {
  organType?: string;
  bloodType?: string;
  status?: string;
  location?: string;
  minMatchScore?: number;
  maxMatchScore?: number;
  availableOnly?: boolean;
}

// ユーザー・認証関連の型定義
export interface User {
  id: string;
  username: string;
  email: string;
  role: 'ADMIN' | 'DOCTOR' | 'NURSE' | 'COORDINATOR';
  firstName: string;
  lastName: string;
  isActive: boolean;
  lastLoginAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  user: User;
  token: string;
  refreshToken: string;
  expiresIn: number;
}

// ダッシュボード関連の型定義
export interface DashboardStats {
  totalPatients: number;
  activePatients: number;
  totalOrgans: number;
  availableOrgans: number;
  pendingCompatibilityChecks: number;
  completedTransplants: number;
  monthlyStats: {
    month: string;
    patients: number;
    organs: number;
    transplants: number;
  }[];
}

// エラー関連の型定義
export interface ApiError {
  message: string;
  code: string;
  details?: any;
  timestamp: string;
}

// フォーム関連の型定義
export interface FormField {
  name: string;
  label: string;
  type: 'text' | 'email' | 'password' | 'number' | 'select' | 'textarea' | 'date';
  required?: boolean;
  options?: { value: string; label: string }[];
  validation?: any;
}

/**
 * 共通型定義
 * 
 * システム全体で使用される共通の型定義
 */

/** ステータス型 */
export type Status = 'ACTIVE' | 'INACTIVE' | 'PENDING' | 'COMPLETED' | 'CANCELLED';

/** 性別型 */
export type Gender = 'M' | 'F';

/** 血液型 */
export type BloodType = 'A+' | 'A-' | 'B+' | 'B-' | 'AB+' | 'AB-' | 'O+' | 'O-';

/** 臓器タイプ */
export type OrganType = 'KIDNEY' | 'LIVER' | 'HEART' | 'LUNG' | 'PANCREAS' | 'INTESTINE';

/** 優先度レベル */
export type PriorityLevel = 1 | 2 | 3 | 4 | 5; 