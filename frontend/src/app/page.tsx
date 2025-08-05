'use client';

import { useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { 
  UserGroupIcon, 
  HeartIcon, 
  ChartBarIcon, 
  BellIcon,
  DocumentTextIcon,
  CogIcon,
  ArrowRightIcon
} from '@heroicons/react/24/outline';

export default function HomePage() {
  const [isLoading, setIsLoading] = useState(false);

  const features = [
    {
      icon: UserGroupIcon,
      title: '患者管理',
      description: '患者情報の登録・更新・検索機能',
      href: '/patients',
      color: 'bg-blue-500',
    },
    {
      icon: HeartIcon,
      title: '臓器管理',
      description: '臓器情報の管理と適合性チェック',
      href: '/organs',
      color: 'bg-green-500',
    },
    {
      icon: ChartBarIcon,
      title: '適合性チェック',
      description: '患者と臓器の適合性を自動判定',
      href: '/compatibility',
      color: 'bg-purple-500',
    },
    {
      icon: BellIcon,
      title: '通知管理',
      description: 'メール・SMS通知の送信管理',
      href: '/notifications',
      color: 'bg-yellow-500',
    },
    {
      icon: DocumentTextIcon,
      title: 'レポート',
      description: '統計レポートと分析機能',
      href: '/reports',
      color: 'bg-red-500',
    },
    {
      icon: CogIcon,
      title: 'システム管理',
      description: 'システム設定とユーザー管理',
      href: '/admin',
      color: 'bg-gray-500',
    },
  ];

  const handleGetStarted = () => {
    setIsLoading(true);
    // 実際のアプリケーションでは認証処理を行う
    setTimeout(() => {
      setIsLoading(false);
    }, 1000);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-green-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <HeartIcon className="h-8 w-8 text-red-500" />
              <h1 className="ml-2 text-2xl font-bold text-gray-900">
                移植管理システム
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              <Link
                href="/login"
                className="text-gray-500 hover:text-gray-700 transition-colors"
              >
                ログイン
              </Link>
              <button
                onClick={handleGetStarted}
                disabled={isLoading}
                className="btn-primary btn-md"
              >
                {isLoading ? '読み込み中...' : '開始する'}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <motion.h2
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="text-4xl font-bold text-gray-900 sm:text-6xl"
            >
              IBMメインフレームから
              <br />
              <span className="text-blue-600">マイクロサービス</span>へ
            </motion.h2>
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="mt-6 text-xl text-gray-600 max-w-3xl mx-auto"
            >
              COBOLシステムを現代的なクラウドネイティブ環境に移行し、
              スケーラブルで保守性の高い移植管理システムを実現します。
            </motion.p>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="mt-10 flex justify-center space-x-4"
            >
              <Link href="/patients" className="btn-primary btn-lg">
                患者管理を開始
                <ArrowRightIcon className="ml-2 h-5 w-5" />
              </Link>
              <Link href="/demo" className="btn-outline btn-lg">
                デモを見る
              </Link>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h3 className="text-3xl font-bold text-gray-900">
              主要機能
            </h3>
            <p className="mt-4 text-lg text-gray-600">
              マイクロサービスアーキテクチャによる高可用性と拡張性
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
                className="card hover:shadow-lg transition-shadow duration-300"
              >
                <Link href={feature.href} className="block p-6">
                  <div className="flex items-center mb-4">
                    <div className={`p-3 rounded-lg ${feature.color}`}>
                      <feature.icon className="h-6 w-6 text-white" />
                    </div>
                    <h4 className="ml-3 text-xl font-semibold text-gray-900">
                      {feature.title}
                    </h4>
                  </div>
                  <p className="text-gray-600">
                    {feature.description}
                  </p>
                </Link>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Technology Stack Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h3 className="text-3xl font-bold text-gray-900">
              技術スタック
            </h3>
            <p className="mt-4 text-lg text-gray-600">
              最新の技術を活用した堅牢なシステム
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {[
              { name: 'Spring Boot', desc: 'バックエンドフレームワーク' },
              { name: 'React + Next.js', desc: 'フロントエンドフレームワーク' },
              { name: 'DB2', desc: 'データベース' },
              { name: 'Docker + K8s', desc: 'コンテナ・オーケストレーション' },
            ].map((tech, index) => (
              <motion.div
                key={tech.name}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
                className="text-center"
              >
                <div className="bg-white rounded-lg p-6 shadow-sm">
                  <h4 className="text-lg font-semibold text-gray-900 mb-2">
                    {tech.name}
                  </h4>
                  <p className="text-gray-600 text-sm">
                    {tech.desc}
                  </p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <h4 className="text-lg font-semibold mb-4">移植管理システム</h4>
              <p className="text-gray-400 text-sm">
                IBMメインフレームCOBOLからマイクロサービスへの移植版
              </p>
            </div>
            <div>
              <h5 className="font-semibold mb-4">機能</h5>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="/patients" className="hover:text-white">患者管理</Link></li>
                <li><Link href="/organs" className="hover:text-white">臓器管理</Link></li>
                <li><Link href="/compatibility" className="hover:text-white">適合性チェック</Link></li>
              </ul>
            </div>
            <div>
              <h5 className="font-semibold mb-4">技術</h5>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>Spring Boot</li>
                <li>React + Next.js</li>
                <li>DB2</li>
                <li>Docker</li>
              </ul>
            </div>
            <div>
              <h5 className="font-semibold mb-4">サポート</h5>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="/docs" className="hover:text-white">ドキュメント</Link></li>
                <li><Link href="/api" className="hover:text-white">API仕様</Link></li>
                <li><Link href="/contact" className="hover:text-white">お問い合わせ</Link></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm text-gray-400">
            <p>&copy; 2024 移植管理システム. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
} 