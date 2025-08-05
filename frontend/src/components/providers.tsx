'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { useState } from 'react';

/**
 * プロバイダーコンポーネントのプロパティ
 * 
 * @interface ProvidersProps
 * @property {React.ReactNode} children - 子コンポーネント
 */
interface ProvidersProps {
  children: React.ReactNode;
}

/**
 * グローバルプロバイダーコンポーネント
 * 
 * React Queryの設定とプロバイダーを提供
 * 
 * @param {ProvidersProps} props - プロバイダーのプロパティ
 * @returns {JSX.Element} プロバイダーでラップされたコンポーネント
 */
export function Providers({ children }: ProvidersProps) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000, // 1分間のキャッシュ有効期間
            gcTime: 10 * 60 * 1000, // 10分間のガベージコレクション時間
            retry: 1, // リトライ回数
            refetchOnWindowFocus: false, // ウィンドウフォーカス時の再取得を無効化
          },
          mutations: {
            retry: 1, // ミューテーションのリトライ回数
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>
      {children}
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  );
} 