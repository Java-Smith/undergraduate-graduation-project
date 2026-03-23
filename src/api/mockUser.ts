/**
 * 虚拟用户（Mock User）
 *
 * 目的：
 * - 为未来接入 Flask 后端的用户体系做接口占位
 * - 让自选列表在“多用户”场景下也能天然扩展（本阶段使用固定演示用户）
 */

export interface MockUser {
  userId: string;
  userName: string;
}

/**
 * 虚拟登录用户（Mock Auth）
 *
 * 你要求的用法类似：
 * - 假装当前登录的用户 ID 是 "user_001"
 * - localStorage 的存取 key 带上这个用户 ID 前缀
 */
export const CURRENT_USER_ID = 'user_001';
export const CURRENT_USER_NAME = '演示用户';

const MOCK_USER: MockUser = {
  userId: CURRENT_USER_ID,
  userName: CURRENT_USER_NAME
};

export const getMockUser = (): MockUser => MOCK_USER;

export const getMockUserId = (): string => MOCK_USER.userId;

