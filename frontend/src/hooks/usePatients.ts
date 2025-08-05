/**
 * 患者管理カスタムフック
 * 
 * React Queryを使用した患者データの管理
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'react-hot-toast';
import { Patient, PatientSearchParams, PaginatedResponse } from '@/types';
import { apiClient } from '@/lib/api';

/**
 * 患者関連のクエリキー
 */
export const patientKeys = {
  all: ['patients'] as const,
  lists: () => [...patientKeys.all, 'list'] as const,
  list: (params: PatientSearchParams) => [...patientKeys.lists(), params] as const,
  details: () => [...patientKeys.all, 'detail'] as const,
  detail: (id: string) => [...patientKeys.details(), id] as const,
  search: (type: string, value: string) => [...patientKeys.all, 'search', type, value] as const,
  highPriority: (minPriority: number) => [...patientKeys.all, 'highPriority', minPriority] as const,
  active: () => [...patientKeys.all, 'active'] as const,
  stats: (type: string) => [...patientKeys.all, 'stats', type] as const,
};

/**
 * 患者一覧取得フック
 */
export const usePatients = (params?: PatientSearchParams) => {
  return useQuery({
    queryKey: patientKeys.list(params || {}),
    queryFn: () => apiClient.patients.getAll(params),
    staleTime: 5 * 60 * 1000, // 5分
    gcTime: 10 * 60 * 1000, // 10分
  });
};

/**
 * 患者詳細取得フック
 */
export const usePatient = (patientId: string) => {
  return useQuery({
    queryKey: patientKeys.detail(patientId),
    queryFn: () => apiClient.patients.getById(patientId),
    enabled: !!patientId,
    staleTime: 5 * 60 * 1000, // 5分
    gcTime: 10 * 60 * 1000, // 10分
  });
};

/**
 * 患者作成フック
 */
export const useCreatePatient = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (patient: Omit<Patient, 'patientId' | 'createdAt' | 'updatedAt'>) =>
      apiClient.patients.create(patient),
    onSuccess: (newPatient) => {
      // 患者一覧を更新
      queryClient.setQueryData<PaginatedResponse<Patient>>(
        patientKeys.list({}),
        (oldData) => {
          if (!oldData) return oldData;
          return {
            ...oldData,
            content: [newPatient, ...oldData.content],
            totalElements: oldData.totalElements + 1,
          };
        }
      );

      // 患者詳細キャッシュを設定
      queryClient.setQueryData(patientKeys.detail(newPatient.patientId), newPatient);

      toast.success('患者が正常に作成されました');
    },
    onError: (error) => {
      toast.error(error instanceof Error ? error.message : '患者の作成に失敗しました');
    },
  });
};

/**
 * 患者更新フック
 */
export const useUpdatePatient = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ patientId, patient }: { patientId: string; patient: Partial<Patient> }) =>
      apiClient.patients.update(patientId, patient),
    onSuccess: (updatedPatient) => {
      // 患者一覧を更新
      queryClient.setQueryData<PaginatedResponse<Patient>>(
        patientKeys.list({}),
        (oldData) => {
          if (!oldData) return oldData;
          return {
            ...oldData,
            content: oldData.content.map(p =>
              p.patientId === updatedPatient.patientId ? updatedPatient : p
            ),
          };
        }
      );

      // 患者詳細キャッシュを更新
      queryClient.setQueryData(patientKeys.detail(updatedPatient.patientId), updatedPatient);

      // 関連するクエリを無効化
      queryClient.invalidateQueries({ queryKey: patientKeys.lists() });

      toast.success('患者情報が正常に更新されました');
    },
    onError: (error) => {
      toast.error(error instanceof Error ? error.message : '患者の更新に失敗しました');
    },
  });
};

/**
 * 患者削除フック
 */
export const useDeletePatient = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (patientId: string) => apiClient.patients.delete(patientId),
    onSuccess: (_, patientId) => {
      // 患者一覧から削除
      queryClient.setQueryData<PaginatedResponse<Patient>>(
        patientKeys.list({}),
        (oldData) => {
          if (!oldData) return oldData;
          return {
            ...oldData,
            content: oldData.content.filter(p => p.patientId !== patientId),
            totalElements: oldData.totalElements - 1,
          };
        }
      );

      // 患者詳細キャッシュを削除
      queryClient.removeQueries({ queryKey: patientKeys.detail(patientId) });

      // 関連するクエリを無効化
      queryClient.invalidateQueries({ queryKey: patientKeys.lists() });

      toast.success('患者が正常に削除されました');
    },
    onError: (error) => {
      toast.error(error instanceof Error ? error.message : '患者の削除に失敗しました');
    },
  });
};

/**
 * 患者検索フック（名前）
 */
export const useSearchPatientsByName = (name: string) => {
  return useQuery({
    queryKey: patientKeys.search('name', name),
    queryFn: () => apiClient.patients.searchByName(name),
    enabled: !!name && name.length >= 2,
    staleTime: 2 * 60 * 1000, // 2分
    gcTime: 5 * 60 * 1000, // 5分
  });
};

/**
 * 患者検索フック（血液型）
 */
export const useSearchPatientsByBloodType = (bloodType: string) => {
  return useQuery({
    queryKey: patientKeys.search('bloodType', bloodType),
    queryFn: () => apiClient.patients.searchByBloodType(bloodType),
    enabled: !!bloodType,
    staleTime: 5 * 60 * 1000, // 5分
    gcTime: 10 * 60 * 1000, // 10分
  });
};

/**
 * 患者検索フック（必要な臓器）
 */
export const useSearchPatientsByOrganNeeded = (organNeeded: string) => {
  return useQuery({
    queryKey: patientKeys.search('organNeeded', organNeeded),
    queryFn: () => apiClient.patients.searchByOrganNeeded(organNeeded),
    enabled: !!organNeeded,
    staleTime: 5 * 60 * 1000, // 5分
    gcTime: 10 * 60 * 1000, // 10分
  });
};

/**
 * 高優先度患者取得フック
 */
export const useHighPriorityPatients = (minPriority: number = 4) => {
  return useQuery({
    queryKey: patientKeys.highPriority(minPriority),
    queryFn: () => apiClient.patients.getHighPriority(minPriority),
    staleTime: 2 * 60 * 1000, // 2分
    gcTime: 5 * 60 * 1000, // 5分
  });
};

/**
 * アクティブ患者取得フック
 */
export const useActivePatients = () => {
  return useQuery({
    queryKey: patientKeys.active(),
    queryFn: () => apiClient.patients.getActive(),
    staleTime: 2 * 60 * 1000, // 2分
    gcTime: 5 * 60 * 1000, // 5分
  });
};

/**
 * 患者統計フック（臓器タイプ別）
 */
export const usePatientStatsByOrganType = () => {
  return useQuery({
    queryKey: patientKeys.stats('organType'),
    queryFn: () => apiClient.patients.getStatsByOrganType(),
    staleTime: 10 * 60 * 1000, // 10分
    gcTime: 30 * 60 * 1000, // 30分
  });
};

/**
 * 患者統計フック（血液型別）
 */
export const usePatientStatsByBloodType = () => {
  return useQuery({
    queryKey: patientKeys.stats('bloodType'),
    queryFn: () => apiClient.patients.getStatsByBloodType(),
    staleTime: 10 * 60 * 1000, // 10分
    gcTime: 30 * 60 * 1000, // 30分
  });
};

/**
 * 患者ステータス更新フック
 */
export const useUpdatePatientStatus = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ patientId, status }: { patientId: string; status: string }) =>
      apiClient.patients.update(patientId, { status }),
    onSuccess: (updatedPatient) => {
      // 患者一覧を更新
      queryClient.setQueryData<PaginatedResponse<Patient>>(
        patientKeys.list({}),
        (oldData) => {
          if (!oldData) return oldData;
          return {
            ...oldData,
            content: oldData.content.map(p =>
              p.patientId === updatedPatient.patientId ? updatedPatient : p
            ),
          };
        }
      );

      // 患者詳細キャッシュを更新
      queryClient.setQueryData(patientKeys.detail(updatedPatient.patientId), updatedPatient);

      // 関連するクエリを無効化
      queryClient.invalidateQueries({ queryKey: patientKeys.lists() });

      toast.success('患者ステータスが正常に更新されました');
    },
    onError: (error) => {
      toast.error(error instanceof Error ? error.message : '患者ステータスの更新に失敗しました');
    },
  });
};

/**
 * 患者優先度更新フック
 */
export const useUpdatePatientPriority = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ patientId, priorityLevel }: { patientId: string; priorityLevel: number }) =>
      apiClient.patients.update(patientId, { priorityLevel }),
    onSuccess: (updatedPatient) => {
      // 患者一覧を更新
      queryClient.setQueryData<PaginatedResponse<Patient>>(
        patientKeys.list({}),
        (oldData) => {
          if (!oldData) return oldData;
          return {
            ...oldData,
            content: oldData.content.map(p =>
              p.patientId === updatedPatient.patientId ? updatedPatient : p
            ),
          };
        }
      );

      // 患者詳細キャッシュを更新
      queryClient.setQueryData(patientKeys.detail(updatedPatient.patientId), updatedPatient);

      // 関連するクエリを無効化
      queryClient.invalidateQueries({ queryKey: patientKeys.lists() });

      toast.success('患者優先度が正常に更新されました');
    },
    onError: (error) => {
      toast.error(error instanceof Error ? error.message : '患者優先度の更新に失敗しました');
    },
  });
}; 