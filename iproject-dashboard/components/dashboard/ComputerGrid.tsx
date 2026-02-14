'use client'

import { useState } from 'react'
import type { Computer } from '@/types'
import ComputerCard from './ComputerCard'
import { commandsAPI } from '@/lib/api'

interface Props {
    computers: Computer[]
    onRefresh: () => void
}

export default function ComputerGrid({ computers, onRefresh }: Props) {
    const [selectedComputer, setSelectedComputer] = useState<Computer | null>(null)

    const handleLockAll = async () => {
        if (!confirm('Lock all online computers?')) return

        const onlineComputers = computers.filter((c) => c.status === 'online')

        for (const computer of onlineComputers) {
            try {
                await commandsAPI.send({
                    machine_name: computer.machine_name,
                    command_type: 'lock',
                    parameters: { message: 'All computers locked by teacher' },
                })
            } catch (error) {
                console.error(`Failed to lock ${computer.machine_name}:`, error)
            }
        }

        setTimeout(onRefresh, 1000)
    }

    const handleUnlockAll = async () => {
        if (!confirm('Unlock all locked computers?')) return

        const lockedComputers = computers.filter((c) => c.status === 'locked')

        for (const computer of lockedComputers) {
            try {
                await commandsAPI.send({
                    machine_name: computer.machine_name,
                    command_type: 'unlock',
                })
            } catch (error) {
                console.error(`Failed to unlock ${computer.machine_name}:`, error)
            }
        }

        setTimeout(onRefresh, 1000)
    }

    const onlineCount = computers.filter((c) => c.status === 'online').length
    const lockedCount = computers.filter((c) => c.status === 'locked').length

    return (
        <div className="bg-white rounded-lg shadow-sm p-6">
            {/* Control Bar */}
            <div className="flex justify-between items-center mb-6">
                <div>
                    <h2 className="text-lg font-semibold text-gray-900">Student Computers</h2>
                    <p className="text-sm text-gray-600 mt-1">
                        {onlineCount} online • {lockedCount} locked
                    </p>
                </div>
                <div className="flex gap-2">
                    <button
                        onClick={handleLockAll}
                        className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-sm font-medium rounded-lg transition-colors"
                    >
                        🔒 Lock All
                    </button>
                    <button
                        onClick={handleUnlockAll}
                        className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-sm font-medium rounded-lg transition-colors"
                    >
                        🔓 Unlock All
                    </button>
                    <button
                        onClick={onRefresh}
                        className="px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 text-sm font-medium rounded-lg transition-colors"
                    >
                        ↻ Refresh
                    </button>
                </div>
            </div>

            {/* Computer Grid */}
            {computers.length === 0 ? (
                <div className="text-center py-12">
                    <p className="text-gray-500">No computers connected yet</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {computers.map((computer) => (
                        <ComputerCard
                            key={computer.id}
                            computer={computer}
                            onClick={() => setSelectedComputer(computer)}
                            onRefresh={onRefresh}
                        />
                    ))}
                </div>
            )}
        </div>
    )
}
