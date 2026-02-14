'use client'

import { useState, useEffect } from 'react'
import type { Alert } from '@/types'
import { alertsAPI } from '@/lib/api'

export default function AlertsPanel() {
    const [alerts, setAlerts] = useState<Alert[]>([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        loadAlerts()
        const interval = setInterval(loadAlerts, 15000) // Refresh every 15 seconds
        return () => clearInterval(interval)
    }, [])

    const loadAlerts = async () => {
        try {
            const data = await alertsAPI.list(false, 10)
            setAlerts(data)
        } catch (error) {
            console.error('Failed to load alerts:', error)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="bg-white rounded-lg shadow-sm p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Alerts</h2>

            {loading ? (
                <div className="text-center py-4">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
                </div>
            ) : alerts.length === 0 ? (
                <div className="text-center py-8">
                    <p className="text-gray-500">No active alerts</p>
                </div>
            ) : (
                <div className="space-y-3">
                    {alerts.map((alert) => (
                        <div
                            key={alert.id}
                            className="border border-red-200 bg-red-50 rounded-lg p-3"
                        >
                            <div className="flex items-start gap-2">
                                <span className="text-red-600 text-lg">⚠️</span>
                                <div className="flex-1 min-w-0">
                                    <p className="text-sm font-medium text-gray-900 truncate">
                                        Alert triggered
                                    </p>
                                    <p className="text-xs text-gray-600 mt-1">
                                        {new Date(alert.triggered_at).toLocaleString()}
                                    </p>
                                    {alert.details && (
                                        <p className="text-xs text-gray-700 mt-2 break-words">
                                            {JSON.stringify(alert.details)}
                                        </p>
                                    )}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
