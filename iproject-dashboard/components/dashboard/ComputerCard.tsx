'use client'

import { useState, useEffect } from 'react'
import type { Computer, Screenshot } from '@/types'
import { screenshotsAPI, commandsAPI } from '@/lib/api'

interface Props {
    computer: Computer
    onClick: () => void
    onRefresh: () => void
}

export default function ComputerCard({ computer, onClick, onRefresh }: Props) {
    const [screenshot, setScreenshot] = useState<Screenshot | null>(null)
    const [imageError, setImageError] = useState(false)

    useEffect(() => {
        loadScreenshot()
        const interval = setInterval(loadScreenshot, 10000) // Refresh every 10 seconds
        return () => clearInterval(interval)
    }, [computer.machine_name])

    const loadScreenshot = async () => {
        try {
            const screenshots = await screenshotsAPI.list(computer.machine_name, 1)
            if (screenshots.length > 0) {
                setScreenshot(screenshots[0])
                setImageError(false)
            }
        } catch (error) {
            console.error('Failed to load screenshot:', error)
        }
    }

    const handleLock = async (e: React.MouseEvent) => {
        e.stopPropagation()
        try {
            await commandsAPI.send({
                machine_name: computer.machine_name,
                command_type: 'lock',
                parameters: { message: 'Screen locked by teacher' },
            })
            setTimeout(onRefresh, 1000)
        } catch (error) {
            console.error('Failed to lock computer:', error)
        }
    }

    const handleUnlock = async (e: React.MouseEvent) => {
        e.stopPropagation()
        try {
            await commandsAPI.send({
                machine_name: computer.machine_name,
                command_type: 'unlock',
            })
            setTimeout(onRefresh, 1000)
        } catch (error) {
            console.error('Failed to unlock computer:', error)
        }
    }

    const statusColors = {
        online: 'bg-green-500',
        offline: 'bg-gray-400',
        locked: 'bg-red-500',
    }

    const statusText = {
        online: 'Online',
        offline: 'Offline',
        locked: 'Locked',
    }

    return (
        <div
            onClick={onClick}
            className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-lg transition-all cursor-pointer"
        >
            {/* Header */}
            <div className="flex justify-between items-start mb-3">
                <div>
                    <h3 className="font-semibold text-gray-900">{computer.machine_name}</h3>
                    <div className="flex items-center gap-2 mt-1">
                        <span className={`inline-block w-2 h-2 rounded-full ${statusColors[computer.status]}`}></span>
                        <span className="text-xs text-gray-600">{statusText[computer.status]}</span>
                    </div>
                </div>
                {computer.status === 'online' && (
                    <button
                        onClick={handleLock}
                        className="p-1 text-sm hover:bg-gray-100 rounded"
                        title="Lock screen"
                    >
                        🔒
                    </button>
                )}
                {computer.status === 'locked' && (
                    <button
                        onClick={handleUnlock}
                        className="p-1 text-sm hover:bg-gray-100 rounded"
                        title="Unlock screen"
                    >
                        🔓
                    </button>
                )}
            </div>

            {/* Screenshot Preview */}
            <div className="aspect-video bg-gray-100 rounded overflow-hidden mb-3">
                {screenshot && !imageError ? (
                    <img
                        src={screenshotsAPI.getImageUrl(screenshot.image_path)}
                        alt="Screenshot"
                        className="w-full h-full object-cover"
                        onError={() => setImageError(true)}
                    />
                ) : (
                    <div className="w-full h-full flex items-center justify-center text-gray-400 text-sm">
                        {computer.status === 'offline' ? 'Offline' : 'No screenshot'}
                    </div>
                )}
            </div>

            {/* Window Info */}
            {screenshot && (
                <div className="text-xs text-gray-600 truncate">
                    <div className="truncate" title={screenshot.window_title}>
                        📱 {screenshot.window_title || 'Unknown window'}
                    </div>
                    {screenshot.active_url && (
                        <div className="truncate mt-1" title={screenshot.active_url}>
                            🌐 {screenshot.active_url}
                        </div>
                    )}
                </div>
            )}

            {/* Last Seen */}
            {computer.last_seen_at && (
                <div className="text-xs text-gray-500 mt-2">
                    Last seen: {new Date(computer.last_seen_at).toLocaleTimeString()}
                </div>
            )}
        </div>
    )
}
