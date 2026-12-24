/**
 * Типизированный HTTP-клиент StudyHub на базе axios.
 */
import axios, { type AxiosInstance } from "axios";

/**
 * Общий экземпляр axios с поддержкой refresh-cookie.
 */
export const apiClient: AxiosInstance = axios.create({
  baseURL: "/api/v1",
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});
