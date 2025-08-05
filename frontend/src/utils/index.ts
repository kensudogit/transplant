/**
 * ユーティリティ関数
 * 
 * 移植管理システムで使用される共通ユーティリティ関数
 */

import { format, parseISO, isValid } from 'date-fns';
import { ja } from 'date-fns/locale';
import { 
  Patient, 
  Organ, 
  CompatibilityCheck,
  BloodType,
  OrganType,
  Gender,
  Status,
  PriorityLevel,
  CompatibilityStatus,
} from '@/types';
import {
  BLOOD_TYPE_LABELS,
  ORGAN_TYPE_LABELS,
  GENDER_LABELS,
  STATUS_LABELS,
  PRIORITY_LABELS,
  COMPATIBILITY_STATUS_LABELS,
  DATE_FORMATS,
  VALIDATION,
} from '@/constants';

/**
 * 日付フォーマット関数
 * 
 * @param date - 日付文字列またはDateオブジェクト
 * @param formatStr - フォーマット文字列
 * @returns フォーマットされた日付文字列
 */
export const formatDate = (
  date: string | Date | null | undefined,
  formatStr: string = DATE_FORMATS.DISPLAY
): string => {
  if (!date) return '-';
  
  try {
    const dateObj = typeof date === 'string' ? parseISO(date) : date;
    if (!isValid(dateObj)) return '-';
    
    return format(dateObj, formatStr, { locale: ja });
  } catch {
    return '-';
  }
};

/**
 * 日時フォーマット関数
 * 
 * @param date - 日付文字列またはDateオブジェクト
 * @returns フォーマットされた日時文字列
 */
export const formatDateTime = (date: string | Date | null | undefined): string => {
  return formatDate(date, DATE_FORMATS.DATETIME);
};

/**
 * 血液型ラベル取得関数
 * 
 * @param bloodType - 血液型
 * @returns 血液型ラベル
 */
export const getBloodTypeLabel = (bloodType: BloodType | string): string => {
  return BLOOD_TYPE_LABELS[bloodType as BloodType] || bloodType;
};

/**
 * 臓器タイプラベル取得関数
 * 
 * @param organType - 臓器タイプ
 * @returns 臓器タイプラベル
 */
export const getOrganTypeLabel = (organType: OrganType | string): string => {
  return ORGAN_TYPE_LABELS[organType as OrganType] || organType;
};

/**
 * 性別ラベル取得関数
 * 
 * @param gender - 性別
 * @returns 性別ラベル
 */
export const getGenderLabel = (gender: Gender | string): string => {
  return GENDER_LABELS[gender as Gender] || gender;
};

/**
 * ステータスラベル取得関数
 * 
 * @param status - ステータス
 * @returns ステータスラベル
 */
export const getStatusLabel = (status: Status | string): string => {
  return STATUS_LABELS[status as Status] || status;
};

/**
 * 優先度ラベル取得関数
 * 
 * @param priority - 優先度
 * @returns 優先度ラベル
 */
export const getPriorityLabel = (priority: PriorityLevel | number): string => {
  return PRIORITY_LABELS[priority as PriorityLevel] || priority.toString();
};

/**
 * 適合性ステータスラベル取得関数
 * 
 * @param status - 適合性ステータス
 * @returns 適合性ステータスラベル
 */
export const getCompatibilityStatusLabel = (status: CompatibilityStatus | string): string => {
  return COMPATIBILITY_STATUS_LABELS[status as CompatibilityStatus] || status;
};

/**
 * 患者ID生成関数
 * 
 * @returns 新しい患者ID
 */
export const generatePatientId = (): string => {
  const timestamp = Date.now().toString();
  const random = Math.random().toString(36).substring(2, 8).toUpperCase();
  return `P${timestamp.slice(-6)}${random}`;
};

/**
 * 臓器ID生成関数
 * 
 * @returns 新しい臓器ID
 */
export const generateOrganId = (): string => {
  const timestamp = Date.now().toString();
  const random = Math.random().toString(36).substring(2, 8).toUpperCase();
  return `O${timestamp.slice(-6)}${random}`;
};

/**
 * 患者情報バリデーション関数
 * 
 * @param patient - 患者情報
 * @returns バリデーション結果
 */
export const validatePatient = (patient: Partial<Patient>): { isValid: boolean; errors: string[] } => {
  const errors: string[] = [];

  if (!patient.patientName || patient.patientName.trim().length === 0) {
    errors.push('患者名は必須です');
  } else if (patient.patientName.length > VALIDATION.PATIENT_NAME_MAX_LENGTH) {
    errors.push(`患者名は${VALIDATION.PATIENT_NAME_MAX_LENGTH}文字以内で入力してください`);
  }

  if (patient.patientAge === undefined || patient.patientAge === null) {
    errors.push('年齢は必須です');
  } else if (patient.patientAge < VALIDATION.PATIENT_AGE_MIN || patient.patientAge > VALIDATION.PATIENT_AGE_MAX) {
    errors.push(`年齢は${VALIDATION.PATIENT_AGE_MIN}歳以上${VALIDATION.PATIENT_AGE_MAX}歳以下で入力してください`);
  }

  if (!patient.patientGender) {
    errors.push('性別は必須です');
  } else if (!Object.values(GENDER_LABELS).includes(patient.patientGender as any)) {
    errors.push('有効な性別を選択してください');
  }

  if (!patient.bloodType) {
    errors.push('血液型は必須です');
  } else if (!Object.values(BLOOD_TYPE_LABELS).includes(patient.bloodType as any)) {
    errors.push('有効な血液型を選択してください');
  }

  if (!patient.organNeeded || patient.organNeeded.trim().length === 0) {
    errors.push('必要な臓器は必須です');
  }

  if (patient.priorityLevel === undefined || patient.priorityLevel === null) {
    errors.push('優先度は必須です');
  } else if (patient.priorityLevel < VALIDATION.PRIORITY_LEVEL_MIN || patient.priorityLevel > VALIDATION.PRIORITY_LEVEL_MAX) {
    errors.push(`優先度は${VALIDATION.PRIORITY_LEVEL_MIN}以上${VALIDATION.PRIORITY_LEVEL_MAX}以下で入力してください`);
  }

  return {
    isValid: errors.length === 0,
    errors,
  };
};

/**
 * 臓器情報バリデーション関数
 * 
 * @param organ - 臓器情報
 * @returns バリデーション結果
 */
export const validateOrgan = (organ: Partial<Organ>): { isValid: boolean; errors: string[] } => {
  const errors: string[] = [];

  if (!organ.donorId || organ.donorId.trim().length === 0) {
    errors.push('ドナーIDは必須です');
  }

  if (!organ.organType || organ.organType.trim().length === 0) {
    errors.push('臓器タイプは必須です');
  } else if (!Object.values(ORGAN_TYPE_LABELS).includes(organ.organType as any)) {
    errors.push('有効な臓器タイプを選択してください');
  }

  if (!organ.bloodType) {
    errors.push('血液型は必須です');
  } else if (!Object.values(BLOOD_TYPE_LABELS).includes(organ.bloodType as any)) {
    errors.push('有効な血液型を選択してください');
  }

  if (!organ.tissueType || organ.tissueType.trim().length === 0) {
    errors.push('組織タイプは必須です');
  }

  if (!organ.donationDate) {
    errors.push('提供日は必須です');
  }

  if (!organ.expiryDate) {
    errors.push('有効期限は必須です');
  }

  if (organ.matchScore === undefined || organ.matchScore === null) {
    errors.push('適合スコアは必須です');
  } else if (organ.matchScore < VALIDATION.MATCH_SCORE_MIN || organ.matchScore > VALIDATION.MATCH_SCORE_MAX) {
    errors.push(`適合スコアは${VALIDATION.MATCH_SCORE_MIN}以上${VALIDATION.MATCH_SCORE_MAX}以下で入力してください`);
  }

  return {
    isValid: errors.length === 0,
    errors,
  };
};

/**
 * 適合性スコア計算関数
 * 
 * @param patient - 患者情報
 * @param organ - 臓器情報
 * @returns 適合性スコア（0-100）
 */
export const calculateCompatibilityScore = (patient: Patient, organ: Organ): number => {
  let score = 0;

  // 血液型適合性（40点）
  if (patient.bloodType === organ.bloodType) {
    score += 40;
  } else {
    // 血液型の互換性チェック
    const compatibleBloodTypes = getCompatibleBloodTypes(patient.bloodType);
    if (compatibleBloodTypes.includes(organ.bloodType)) {
      score += 20;
    }
  }

  // 組織タイプ適合性（30点）
  if (patient.organNeeded === organ.organType) {
    score += 30;
  }

  // 年齢適合性（20点）
  const ageScore = calculateAgeCompatibilityScore(patient.patientAge);
  score += ageScore;

  // 優先度ボーナス（10点）
  if (patient.priorityLevel >= 4) {
    score += 10;
  }

  return Math.min(score, 100);
};

/**
 * 互換性のある血液型を取得
 * 
 * @param bloodType - 血液型
 * @returns 互換性のある血液型の配列
 */
export const getCompatibleBloodTypes = (bloodType: BloodType): BloodType[] => {
  const compatibilityMap: Record<BloodType, BloodType[]> = {
    'A+': ['A+', 'AB+'],
    'A-': ['A+', 'A-', 'AB+', 'AB-'],
    'B+': ['B+', 'AB+'],
    'B-': ['B+', 'B-', 'AB+', 'AB-'],
    'AB+': ['AB+'],
    'AB-': ['AB+', 'AB-'],
    'O+': ['A+', 'B+', 'AB+', 'O+'],
    'O-': ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
  };

  return compatibilityMap[bloodType] || [];
};

/**
 * 年齢適合性スコア計算
 * 
 * @param age - 年齢
 * @returns 年齢適合性スコア（0-20点）
 */
export const calculateAgeCompatibilityScore = (age: number): number => {
  if (age < 18) return 10;
  if (age >= 18 && age <= 65) return 20;
  if (age > 65 && age <= 75) return 15;
  return 10;
};

/**
 * 文字列の長さを制限する関数
 * 
 * @param str - 対象文字列
 * @param maxLength - 最大長
 * @returns 制限された文字列
 */
export const truncateString = (str: string, maxLength: number): string => {
  if (str.length <= maxLength) return str;
  return str.substring(0, maxLength) + '...';
};

/**
 * 数値を3桁区切りでフォーマットする関数
 * 
 * @param num - 数値
 * @returns フォーマットされた文字列
 */
export const formatNumber = (num: number): string => {
  return num.toLocaleString('ja-JP');
};

/**
 * パーセンテージをフォーマットする関数
 * 
 * @param value - 値
 * @param total - 合計
 * @returns フォーマットされたパーセンテージ
 */
export const formatPercentage = (value: number, total: number): string => {
  if (total === 0) return '0%';
  const percentage = (value / total) * 100;
  return `${percentage.toFixed(1)}%`;
};

/**
 * 配列を指定されたサイズのチャンクに分割する関数
 * 
 * @param array - 対象配列
 * @param size - チャンクサイズ
 * @returns 分割された配列
 */
export const chunkArray = <T>(array: T[], size: number): T[][] => {
  const chunks: T[][] = [];
  for (let i = 0; i < array.length; i += size) {
    chunks.push(array.slice(i, i + size));
  }
  return chunks;
};

/**
 * オブジェクトから指定されたキーを除外する関数
 * 
 * @param obj - 対象オブジェクト
 * @param keys - 除外するキーの配列
 * @returns 除外後のオブジェクト
 */
export const omitKeys = <T extends Record<string, any>, K extends keyof T>(
  obj: T,
  keys: K[]
): Omit<T, K> => {
  const result = { ...obj };
  keys.forEach(key => delete result[key]);
  return result;
};

/**
 * オブジェクトから指定されたキーのみを取得する関数
 * 
 * @param obj - 対象オブジェクト
 * @param keys - 取得するキーの配列
 * @returns 取得したオブジェクト
 */
export const pickKeys = <T extends Record<string, any>, K extends keyof T>(
  obj: T,
  keys: K[]
): Pick<T, K> => {
  const result = {} as Pick<T, K>;
  keys.forEach(key => {
    if (key in obj) {
      result[key] = obj[key];
    }
  });
  return result;
};

/**
 * デバウンス関数
 * 
 * @param func - 実行する関数
 * @param delay - 遅延時間（ミリ秒）
 * @returns デバウンスされた関数
 */
export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  delay: number
): ((...args: Parameters<T>) => void) => {
  let timeoutId: NodeJS.Timeout;
  
  return (...args: Parameters<T>) => {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => func(...args), delay);
  };
};

/**
 * スロットル関数
 * 
 * @param func - 実行する関数
 * @param delay - 遅延時間（ミリ秒）
 * @returns スロットルされた関数
 */
export const throttle = <T extends (...args: any[]) => any>(
  func: T,
  delay: number
): ((...args: Parameters<T>) => void) => {
  let lastCall = 0;
  
  return (...args: Parameters<T>) => {
    const now = Date.now();
    if (now - lastCall >= delay) {
      lastCall = now;
      func(...args);
    }
  };
};

/**
 * ローカルストレージにデータを保存する関数
 * 
 * @param key - キー
 * @param value - 値
 */
export const setLocalStorage = <T>(key: string, value: T): void => {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch (error) {
    console.error('ローカルストレージへの保存に失敗しました:', error);
  }
};

/**
 * ローカルストレージからデータを取得する関数
 * 
 * @param key - キー
 * @param defaultValue - デフォルト値
 * @returns 取得した値
 */
export const getLocalStorage = <T>(key: string, defaultValue: T): T => {
  try {
    const item = localStorage.getItem(key);
    return item ? JSON.parse(item) : defaultValue;
  } catch (error) {
    console.error('ローカルストレージからの取得に失敗しました:', error);
    return defaultValue;
  }
};

/**
 * ローカルストレージからデータを削除する関数
 * 
 * @param key - キー
 */
export const removeLocalStorage = (key: string): void => {
  try {
    localStorage.removeItem(key);
  } catch (error) {
    console.error('ローカルストレージからの削除に失敗しました:', error);
  }
}; 