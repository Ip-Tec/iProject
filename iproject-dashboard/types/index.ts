// TypeScript type definitions for iProject Dashboard

export interface User {
  id: string
  username: string
  email: string
  role: 'teacher' | 'admin'
  created_at: string
}

export interface Computer {
  id: string
  machine_name: string
  ip_address?: string
  mac_address?: string
  status: 'online' | 'offline' | 'locked'
  last_seen_at?: string
  rustdesk_id?: string
  created_at: string
}

export interface Screenshot {
  id: string
  computer_id: string
  timestamp: string
  window_title?: string
  active_url?: string
  image_path: string
  image_size_bytes?: number
}

export interface ActivityLog {
  id: string
  computer_id: string
  timestamp: string
  activity_type: 'url_visit' | 'app_launch' | 'window_focus'
  details?: Record<string, any>
}

export interface AlertRule {
  id: string
  rule_type: 'url_blacklist' | 'app_blacklist' | 'keyword'
  pattern: string
  severity: 'low' | 'medium' | 'high'
  enabled: boolean
  created_at: string
}

export interface Alert {
  id: string
  computer_id: string
  rule_id?: string
  triggered_at: string
  details?: Record<string, any>
  resolved: boolean
  resolved_at?: string
}

export interface CommandRequest {
  machine_name: string
  command_type: 'lock' | 'unlock' | 'message' | 'network_disable' | 'network_enable'
  parameters?: Record<string, any>
}

export interface WebSocketMessage {
  type: 'screenshot_update' | 'status_update' | 'alert' | 'pong'
  data?: any
}
