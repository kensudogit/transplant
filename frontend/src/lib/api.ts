/**
 * API クライアント
 * 
 * 移植管理システムのバックエンドAPIとの通信を管理
 */

import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { 
  Patient, 
  Organ, 
  CompatibilityCheck, 
  Notification, 
  Report,
  ApiResponse,
  PaginatedResponse,
  PatientSearchParams,
  OrganSearchParams,
  LoginRequest,
  LoginResponse,
  ApiError
} from '@/types';

/**
 * API設定
 */
const API_CONFIG = {
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8080/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
} as const;

/**
 * APIエラークラス
 */
export class ApiClientError extends Error {
  public status: number;
  public code: string;
  public details?: any;

  constructor(message: string, status: number, code: string, details?: any) {
    super(message);
    this.name = 'ApiClientError';
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

/**
 * API クライアントクラス
 */
export class ApiClient {
  private client: AxiosInstance;
  private token: string | null = null;

  constructor() {
    this.client = axios.create(API_CONFIG);
    this.setupInterceptors();
  }

  /**
   * インターセプターの設定
   */
  private setupInterceptors(): void {
    // リクエストインターセプター
    this.client.interceptors.request.use(
      (config) => {
        if (this.token) {
          config.headers.Authorization = `Bearer ${this.token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // レスポンスインターセプター
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        return response;
      },
      (error) => {
        if (error.response) {
          const { status, data } = error.response;
          const apiError: ApiError = {
            message: data.message || 'APIエラーが発生しました',
            code: data.code || 'UNKNOWN_ERROR',
            details: data.details,
            timestamp: new Date().toISOString(),
          };
          throw new ApiClientError(apiError.message, status, apiError.code, apiError.details);
        }
        throw new ApiClientError('ネットワークエラーが発生しました', 0, 'NETWORK_ERROR');
      }
    );
  }

  /**
   * トークンの設定
   */
  public setToken(token: string): void {
    this.token = token;
  }

  /**
   * トークンの削除
   */
  public clearToken(): void {
    this.token = null;
  }

  /**
   * 患者関連API
   */
  public patients = {
    /**
     * 患者一覧取得
     */
    getAll: async (params?: PatientSearchParams): Promise<PaginatedResponse<Patient>> => {
      const response = await this.client.get<PaginatedResponse<Patient>>('/patients', { params });
      return response.data;
    },

    /**
     * 患者詳細取得
     */
    getById: async (patientId: string): Promise<Patient> => {
      const response = await this.client.get<Patient>(`/patients/${patientId}`);
      return response.data;
    },

    /**
     * 患者作成
     */
    create: async (patient: Omit<Patient, 'patientId' | 'createdAt' | 'updatedAt'>): Promise<Patient> => {
      const response = await this.client.post<Patient>('/patients', patient);
      return response.data;
    },

    /**
     * 患者更新
     */
    update: async (patientId: string, patient: Partial<Patient>): Promise<Patient> => {
      const response = await this.client.put<Patient>(`/patients/${patientId}`, patient);
      return response.data;
    },

    /**
     * 患者削除
     */
    delete: async (patientId: string): Promise<void> => {
      await this.client.delete(`/patients/${patientId}`);
    },

    /**
     * 患者検索（名前）
     */
    searchByName: async (name: string): Promise<Patient[]> => {
      const response = await this.client.get<Patient[]>('/patients/search/name', {
        params: { patientName: name }
      });
      return response.data;
    },

    /**
     * 患者検索（血液型）
     */
    searchByBloodType: async (bloodType: string): Promise<Patient[]> => {
      const response = await this.client.get<Patient[]>('/patients/search/blood-type', {
        params: { bloodType }
      });
      return response.data;
    },

    /**
     * 患者検索（必要な臓器）
     */
    searchByOrganNeeded: async (organNeeded: string): Promise<Patient[]> => {
      const response = await this.client.get<Patient[]>('/patients/search/organ-needed', {
        params: { organNeeded }
      });
      return response.data;
    },

    /**
     * 高優先度患者取得
     */
    getHighPriority: async (minPriority: number = 4): Promise<Patient[]> => {
      const response = await this.client.get<Patient[]>('/patients/search/high-priority', {
        params: { minPriority }
      });
      return response.data;
    },

    /**
     * アクティブ患者取得
     */
    getActive: async (): Promise<Patient[]> => {
      const response = await this.client.get<Patient[]>('/patients/active');
      return response.data;
    },

    /**
     * 患者統計（臓器タイプ別）
     */
    getStatsByOrganType: async (): Promise<Array<[string, number]>> => {
      const response = await this.client.get<Array<[string, number]>>('/patients/statistics/by-organ-type');
      return response.data;
    },

    /**
     * 患者統計（血液型別）
     */
    getStatsByBloodType: async (): Promise<Array<[string, number]>> => {
      const response = await this.client.get<Array<[string, number]>>('/patients/statistics/by-blood-type');
      return response.data;
    },
  };

  /**
   * 臓器関連API
   */
  public organs = {
    /**
     * 臓器一覧取得
     */
    getAll: async (params?: OrganSearchParams): Promise<PaginatedResponse<Organ>> => {
      const response = await this.client.get<PaginatedResponse<Organ>>('/organs', { params });
      return response.data;
    },

    /**
     * 臓器詳細取得
     */
    getById: async (organId: string): Promise<Organ> => {
      const response = await this.client.get<Organ>(`/organs/${organId}`);
      return response.data;
    },

    /**
     * 臓器作成
     */
    create: async (organ: Omit<Organ, 'organId' | 'createdAt' | 'updatedAt'>): Promise<Organ> => {
      const response = await this.client.post<Organ>('/organs', organ);
      return response.data;
    },

    /**
     * 臓器更新
     */
    update: async (organId: string, organ: Partial<Organ>): Promise<Organ> => {
      const response = await this.client.put<Organ>(`/organs/${organId}`, organ);
      return response.data;
    },

    /**
     * 臓器削除
     */
    delete: async (organId: string): Promise<void> => {
      await this.client.delete(`/organs/${organId}`);
    },

    /**
     * 利用可能な臓器取得
     */
    getAvailable: async (): Promise<Organ[]> => {
      const response = await this.client.get<Organ[]>('/organs/available');
      return response.data;
    },
  };

  /**
   * 適合性チェック関連API
   */
  public compatibility = {
    /**
     * 適合性チェック実行
     */
    check: async (patientId: string, organId: string): Promise<CompatibilityCheck> => {
      const response = await this.client.post<CompatibilityCheck>('/compatibility/check', {
        patientId,
        organId,
      });
      return response.data;
    },

    /**
     * 適合性チェック結果取得
     */
    getResult: async (checkId: string): Promise<CompatibilityCheck> => {
      const response = await this.client.get<CompatibilityCheck>(`/compatibility/${checkId}`);
      return response.data;
    },

    /**
     * 適合性チェック履歴取得
     */
    getHistory: async (patientId?: string, organId?: string): Promise<CompatibilityCheck[]> => {
      const params: Record<string, string> = {};
      if (patientId) params.patientId = patientId;
      if (organId) params.organId = organId;
      
      const response = await this.client.get<CompatibilityCheck[]>('/compatibility/history', { params });
      return response.data;
    },
  };

  /**
   * 認証関連API
   */
  public auth = {
    /**
     * ログイン
     */
    login: async (credentials: LoginRequest): Promise<LoginResponse> => {
      const response = await this.client.post<LoginResponse>('/auth/login', credentials);
      const { token } = response.data;
      this.setToken(token);
      return response.data;
    },

    /**
     * ログアウト
     */
    logout: async (): Promise<void> => {
      await this.client.post('/auth/logout');
      this.clearToken();
    },

    /**
     * トークン更新
     */
    refresh: async (refreshToken: string): Promise<LoginResponse> => {
      const response = await this.client.post<LoginResponse>('/auth/refresh', { refreshToken });
      const { token } = response.data;
      this.setToken(token);
      return response.data;
    },
  };
}

/**
 * グローバルAPIクライアントインスタンス
 */
export const apiClient = new ApiClient();

/**
 * 型安全なAPIレスポンスヘルパー
 */
export const createApiResponse = <T>(data: T, message: string = 'Success'): ApiResponse<T> => ({
  data,
  message,
  success: true,
  timestamp: new Date().toISOString(),
});

/**
 * 型安全なページネーションレスポンスヘルパー
 */
export const createPaginatedResponse = <T>(
  content: T[],
  totalElements: number,
  page: number = 0,
  size: number = 20
): PaginatedResponse<T> => ({
  content,
  totalElements,
  totalPages: Math.ceil(totalElements / size),
  size,
  number: page,
  first: page === 0,
  last: page >= Math.ceil(totalElements / size) - 1,
}); 