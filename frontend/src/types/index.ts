// Service Types
export interface Service {
  id: string;
  name: string;
  code: string;
  description: string | null;
  item_label: string;
  user_label: string;
  meta_data_schema: MetadataSchema | null;
  created_at: string;
  updated_at: string;
}

export interface MetadataSchema {
  fields: MetadataField[];
  features?: string[];
}

export interface MetadataField {
  name: string;
  type: 'string' | 'number' | 'array' | 'boolean';
  label: string;
  required?: boolean;
  enum?: string[];
  items?: string;
}

export interface ServiceCreate {
  name: string;
  code: string;
  description?: string;
  item_label?: string;
  user_label?: string;
  meta_data_schema?: MetadataSchema;
}

// Item Types
export interface Item {
  id: string;
  service_id: string;
  external_id: string;
  name: string;
  category: string | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface ItemCreate {
  external_id: string;
  name: string;
  category?: string;
  metadata?: Record<string, unknown>;
}

// User Types
export interface User {
  id: string;
  service_id: string;
  external_id: string;
  metadata: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  external_id: string;
  metadata?: Record<string, unknown>;
}

// Interaction Types
export interface Interaction {
  id: string;
  service_id: string;
  user_id: string;
  item_id: string;
  interaction_type: string;
  value: number | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface InteractionCreate {
  user_external_id: string;
  item_external_id: string;
  interaction_type: string;
  value?: number;
  metadata?: Record<string, unknown>;
}

// Training Types
export interface TrainingJob {
  id: string;
  service_id: string;
  algorithm: string;
  parameters: Record<string, unknown> | null;
  status: 'pending' | 'running' | 'completed' | 'failed';
  progress: number;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface TrainingJobCreate {
  service_id: string;
  algorithm: string;
  parameters?: Record<string, unknown>;
}

// Model Types
export interface Model {
  id: string;
  service_id: string;
  training_job_id: string | null;
  algorithm: string;
  version: number;
  file_path: string | null;
  is_active: boolean;
  created_at: string;
  metrics?: ModelMetric[];
}

export interface ModelMetric {
  metric_name: string;
  metric_value: number;
}

// Recommendation Types
export interface RecommendationItem {
  item_id: string;
  score: number;
  metadata?: Record<string, unknown>;
}

export interface RecommendationResponse {
  user_id?: string;
  item_id?: string;
  recommendations: RecommendationItem[];
  algorithm?: string;
  model_version?: number;
}

// Algorithm Types
export interface Algorithm {
  name: string;
  description: string;
  default_params: Record<string, unknown>;
  param_schema: Record<string, unknown>;
}

// API Response Types
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export interface BulkCreateResponse {
  created: number;
  errors: string[];
  total: number;
}
