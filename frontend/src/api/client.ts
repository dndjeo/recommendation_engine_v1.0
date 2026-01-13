import axios from 'axios';
import type {
  Service,
  ServiceCreate,
  Item,
  ItemCreate,
  User,
  UserCreate,
  Interaction,
  InteractionCreate,
  TrainingJob,
  TrainingJobCreate,
  Model,
  Algorithm,
  RecommendationResponse,
  PaginatedResponse,
  BulkCreateResponse,
} from '../types';

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Services API
export const servicesApi = {
  list: (page = 1, size = 20) =>
    api.get<PaginatedResponse<Service>>('/services', { params: { page, size } }),

  get: (id: string) =>
    api.get<Service>(`/services/${id}`),

  create: (data: ServiceCreate) =>
    api.post<Service>('/services', data),

  update: (id: string, data: Partial<ServiceCreate>) =>
    api.put<Service>(`/services/${id}`, data),

  delete: (id: string) =>
    api.delete(`/services/${id}`),
};

// Items API
export const itemsApi = {
  list: (serviceId: string, page = 1, size = 20, category?: string) =>
    api.get<PaginatedResponse<Item>>(`/services/${serviceId}/items`, {
      params: { page, size, category },
    }),

  get: (serviceId: string, itemId: string) =>
    api.get<Item>(`/services/${serviceId}/items/${itemId}`),

  create: (serviceId: string, data: ItemCreate) =>
    api.post<Item>(`/services/${serviceId}/items`, data),

  createBulk: (serviceId: string, items: ItemCreate[]) =>
    api.post<BulkCreateResponse>(`/services/${serviceId}/items/bulk`, { items }),

  update: (serviceId: string, itemId: string, data: Partial<ItemCreate>) =>
    api.put<Item>(`/services/${serviceId}/items/${itemId}`, data),

  delete: (serviceId: string, itemId: string) =>
    api.delete(`/services/${serviceId}/items/${itemId}`),
};

// Users API
export const usersApi = {
  list: (serviceId: string, page = 1, size = 20) =>
    api.get<PaginatedResponse<User>>(`/services/${serviceId}/users`, {
      params: { page, size },
    }),

  get: (serviceId: string, userId: string) =>
    api.get<User>(`/services/${serviceId}/users/${userId}`),

  create: (serviceId: string, data: UserCreate) =>
    api.post<User>(`/services/${serviceId}/users`, data),

  createBulk: (serviceId: string, users: UserCreate[]) =>
    api.post<BulkCreateResponse>(`/services/${serviceId}/users/bulk`, { users }),

  update: (serviceId: string, userId: string, data: Partial<UserCreate>) =>
    api.put<User>(`/services/${serviceId}/users/${userId}`, data),

  delete: (serviceId: string, userId: string) =>
    api.delete(`/services/${serviceId}/users/${userId}`),
};

// Interactions API
export const interactionsApi = {
  list: (serviceId: string, page = 1, size = 20, filters?: {
    user_id?: string;
    item_id?: string;
    interaction_type?: string;
  }) =>
    api.get<PaginatedResponse<Interaction>>(`/services/${serviceId}/interactions`, {
      params: { page, size, ...filters },
    }),

  create: (serviceId: string, data: InteractionCreate) =>
    api.post<Interaction>(`/services/${serviceId}/interactions`, data),

  createBulk: (serviceId: string, interactions: InteractionCreate[]) =>
    api.post<BulkCreateResponse>(`/services/${serviceId}/interactions/bulk`, { interactions }),
};

// Training API
export const trainingApi = {
  list: (page = 1, size = 20, filters?: {
    service_id?: string;
    status?: string;
  }) =>
    api.get<PaginatedResponse<TrainingJob>>('/training/jobs', {
      params: { page, size, ...filters },
    }),

  get: (jobId: string) =>
    api.get<TrainingJob>(`/training/jobs/${jobId}`),

  create: (data: TrainingJobCreate) =>
    api.post<TrainingJob>('/training/jobs', data),

  cancel: (jobId: string) =>
    api.delete(`/training/jobs/${jobId}`),
};

// Models API
export const modelsApi = {
  list: (page = 1, size = 20, filters?: {
    service_id?: string;
    algorithm?: string;
    is_active?: boolean;
  }) =>
    api.get<PaginatedResponse<Model>>('/models', {
      params: { page, size, ...filters },
    }),

  get: (modelId: string) =>
    api.get<Model>(`/models/${modelId}`),

  activate: (modelId: string) =>
    api.post<Model>(`/models/${modelId}/activate`),

  delete: (modelId: string) =>
    api.delete(`/models/${modelId}`),

  listByService: (serviceId: string, page = 1, size = 20, algorithm?: string) =>
    api.get<PaginatedResponse<Model>>(`/models/services/${serviceId}`, {
      params: { page, size, algorithm },
    }),
};

// Recommendations API
export const recommendApi = {
  forUser: (serviceId: string, userExternalId: string, options?: {
    algorithm?: string;
    top_k?: number;
    exclude_items?: string;
  }) =>
    api.get<RecommendationResponse>(`/recommend/${serviceId}/users/${userExternalId}`, {
      params: options,
    }),

  similarItems: (serviceId: string, itemExternalId: string, options?: {
    algorithm?: string;
    top_k?: number;
  }) =>
    api.get<RecommendationResponse>(`/recommend/${serviceId}/items/${itemExternalId}/similar`, {
      params: options,
    }),

  popular: (serviceId: string, topK = 10) =>
    api.get<RecommendationResponse>(`/recommend/${serviceId}/popular`, {
      params: { top_k: topK },
    }),
};

// Algorithms API
export const algorithmsApi = {
  list: () =>
    api.get<{ algorithms: Algorithm[] }>('/algorithms'),

  get: (name: string) =>
    api.get<Algorithm>(`/algorithms/${name}`),
};

export default api;
