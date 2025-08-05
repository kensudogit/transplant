/**
 * 患者状態管理ストア
 * 
 * Zustandを使用した患者情報の状態管理
 */

import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';
import { Patient, PatientSearchParams, PaginatedResponse } from '@/types';
import { apiClient } from '@/lib/api';

/**
 * 患者ストアの状態インターフェース
 */
interface PatientState {
  // 状態
  patients: Patient[];
  currentPatient: Patient | null;
  loading: boolean;
  error: string | null;
  pagination: {
    totalElements: number;
    totalPages: number;
    currentPage: number;
    pageSize: number;
  };

  // アクション
  fetchPatients: (params?: PatientSearchParams) => Promise<void>;
  fetchPatientById: (patientId: string) => Promise<void>;
  createPatient: (patient: Omit<Patient, 'patientId' | 'createdAt' | 'updatedAt'>) => Promise<void>;
  updatePatient: (patientId: string, patient: Partial<Patient>) => Promise<void>;
  deletePatient: (patientId: string) => Promise<void>;
  searchPatientsByName: (name: string) => Promise<void>;
  searchPatientsByBloodType: (bloodType: string) => Promise<void>;
  searchPatientsByOrganNeeded: (organNeeded: string) => Promise<void>;
  getHighPriorityPatients: (minPriority?: number) => Promise<void>;
  getActivePatients: () => Promise<void>;
  clearError: () => void;
  setCurrentPatient: (patient: Patient | null) => void;
  reset: () => void;
}

/**
 * 初期状態
 */
const initialState = {
  patients: [],
  currentPatient: null,
  loading: false,
  error: null,
  pagination: {
    totalElements: 0,
    totalPages: 0,
    currentPage: 0,
    pageSize: 20,
  },
};

/**
 * 患者ストアの作成
 */
export const usePatientStore = create<PatientState>()(
  devtools(
    persist(
      (set, get) => ({
        ...initialState,

        /**
         * 患者一覧取得
         */
        fetchPatients: async (params?: PatientSearchParams) => {
          set({ loading: true, error: null });
          try {
            const response: PaginatedResponse<Patient> = await apiClient.patients.getAll(params);
            set({
              patients: response.content,
              pagination: {
                totalElements: response.totalElements,
                totalPages: response.totalPages,
                currentPage: response.number,
                pageSize: response.size,
              },
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者一覧の取得に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者詳細取得
         */
        fetchPatientById: async (patientId: string) => {
          set({ loading: true, error: null });
          try {
            const patient = await apiClient.patients.getById(patientId);
            set({
              currentPatient: patient,
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者詳細の取得に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者作成
         */
        createPatient: async (patient: Omit<Patient, 'patientId' | 'createdAt' | 'updatedAt'>) => {
          set({ loading: true, error: null });
          try {
            const newPatient = await apiClient.patients.create(patient);
            const { patients } = get();
            set({
              patients: [newPatient, ...patients],
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者の作成に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者更新
         */
        updatePatient: async (patientId: string, patient: Partial<Patient>) => {
          set({ loading: true, error: null });
          try {
            const updatedPatient = await apiClient.patients.update(patientId, patient);
            const { patients, currentPatient } = get();
            
            // 患者一覧を更新
            const updatedPatients = patients.map(p => 
              p.patientId === patientId ? updatedPatient : p
            );
            
            // 現在の患者も更新
            const updatedCurrentPatient = currentPatient?.patientId === patientId 
              ? updatedPatient 
              : currentPatient;

            set({
              patients: updatedPatients,
              currentPatient: updatedCurrentPatient,
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者の更新に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者削除
         */
        deletePatient: async (patientId: string) => {
          set({ loading: true, error: null });
          try {
            await apiClient.patients.delete(patientId);
            const { patients, currentPatient } = get();
            
            // 患者一覧から削除
            const filteredPatients = patients.filter(p => p.patientId !== patientId);
            
            // 現在の患者も削除
            const updatedCurrentPatient = currentPatient?.patientId === patientId 
              ? null 
              : currentPatient;

            set({
              patients: filteredPatients,
              currentPatient: updatedCurrentPatient,
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者の削除に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者検索（名前）
         */
        searchPatientsByName: async (name: string) => {
          set({ loading: true, error: null });
          try {
            const patients = await apiClient.patients.searchByName(name);
            set({
              patients,
              pagination: {
                totalElements: patients.length,
                totalPages: 1,
                currentPage: 0,
                pageSize: patients.length,
              },
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者検索に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者検索（血液型）
         */
        searchPatientsByBloodType: async (bloodType: string) => {
          set({ loading: true, error: null });
          try {
            const patients = await apiClient.patients.searchByBloodType(bloodType);
            set({
              patients,
              pagination: {
                totalElements: patients.length,
                totalPages: 1,
                currentPage: 0,
                pageSize: patients.length,
              },
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者検索に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 患者検索（必要な臓器）
         */
        searchPatientsByOrganNeeded: async (organNeeded: string) => {
          set({ loading: true, error: null });
          try {
            const patients = await apiClient.patients.searchByOrganNeeded(organNeeded);
            set({
              patients,
              pagination: {
                totalElements: patients.length,
                totalPages: 1,
                currentPage: 0,
                pageSize: patients.length,
              },
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '患者検索に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * 高優先度患者取得
         */
        getHighPriorityPatients: async (minPriority: number = 4) => {
          set({ loading: true, error: null });
          try {
            const patients = await apiClient.patients.getHighPriority(minPriority);
            set({
              patients,
              pagination: {
                totalElements: patients.length,
                totalPages: 1,
                currentPage: 0,
                pageSize: patients.length,
              },
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : '高優先度患者の取得に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * アクティブ患者取得
         */
        getActivePatients: async () => {
          set({ loading: true, error: null });
          try {
            const patients = await apiClient.patients.getActive();
            set({
              patients,
              pagination: {
                totalElements: patients.length,
                totalPages: 1,
                currentPage: 0,
                pageSize: patients.length,
              },
              loading: false,
            });
          } catch (error) {
            set({
              error: error instanceof Error ? error.message : 'アクティブ患者の取得に失敗しました',
              loading: false,
            });
          }
        },

        /**
         * エラークリア
         */
        clearError: () => {
          set({ error: null });
        },

        /**
         * 現在の患者設定
         */
        setCurrentPatient: (patient: Patient | null) => {
          set({ currentPatient: patient });
        },

        /**
         * ストアリセット
         */
        reset: () => {
          set(initialState);
        },
      }),
      {
        name: 'patient-store',
        partialize: (state) => ({
          patients: state.patients,
          currentPatient: state.currentPatient,
          pagination: state.pagination,
        }),
      }
    ),
    {
      name: 'patient-store',
    }
  )
); 