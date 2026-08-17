import { ReactNode } from 'react'

interface StatCardProps {
  icon: ReactNode
  label: string
  value: string
  color: string
  iconColor: string
}

export default function StatCard({ icon, label, value, color, iconColor }: StatCardProps) {
  return (
    <div className={`${color} rounded-lg p-6 border border-gray-200`}>
      <div className={`${iconColor} mb-4`}>
        {icon}
      </div>
      <p className="text-sm text-gray-600 mb-2">{label}</p>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
    </div>
  )
}
