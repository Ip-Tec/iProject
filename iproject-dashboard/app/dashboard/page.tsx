'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import ComputerGrid from '@/components/dashboard/ComputerGrid'
import AlertsPanel from '@/components/dashboard/AlertsPanel'
import { useWebSocket } from '@/lib/websocket'
import { computersAPI } from '@/lib/api'
import type { Computer, WebSocketMessage } from '@/types'

export default function DashboardPage() {
    const router = useRouter()
    const [computers, setComputers] = useState<Computer[]>([])
    const [loading, setLoading] = useState(true)

    // WebSocket connection
    const { isConnected } = useWebSocket((message: WebSocketMessage) => {
        if (message.type === 'screenshot_update') {
            // Refresh specific computer
            loadComputers()
        } else if (message.type === 'status_update') {
            // Update computer status
            const { machine_name, status } = message.data
            setComputers((prev) =>
                prev.map((c) =>
                    c.machine_name === machine_name ? { ...c, status } : c
                )
            )
        }
    })

    const loadComputers = async () => {
        try {
            const data = await computersAPI.list()
            setComputers(data)
        } catch (error) {
            console.error('Failed to load computers:', error)
            // If unauthorized, redirect to login
            if ((error as any).response?.status === 401) {
                router.push('/login')
            }
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        // Check if authenticated
        const token = localStorage.getItem('auth_token')
        if (!token) {
            router.push('/login')
            return
        }

        loadComputers()

        // Refresh every 30 seconds
        const interval = setInterval(loadComputers, 30000)
        return () => clearInterval(interval)
    }, [router])

    const handleLogout = () => {
        localStorage.removeItem('auth_token')
        router.push('/login')
    }

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                    <p className="text-gray-600">Loading dashboard...</p>
                </div>
            </div>
        )
    }

    return (
        <div className="min-h-screen bg-gray-100">
            {/* Header */}
            <header className="bg-white shadow-sm">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
                    <div className="flex justify-between items-center">
                        <div>
                            <h1 className="text-2xl font-bold text-gray-900">iProject Dashboard</h1>
                            <p className="text-sm text-gray-600 mt-1">
                                {computers.length} computers • {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
                            </p>
                        </div>
                        <button
                            onClick={handleLogout}
                            className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                        >
                            Logout
                        </button>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                    {/* Computer Grid */}
                    <div className="lg:col-span-3">
                        <ComputerGrid computers={computers} onRefresh={loadComputers} />
                    </div>

                    {/* Alerts Panel */}
                    <div className="lg:col-span-1">
                        <AlertsPanel />
                    </div>
                </div>
            </main>
        </div>
    )
}
