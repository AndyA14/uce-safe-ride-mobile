export const roles = ['STUDENT', 'DRIVER', 'ADMIN', 'SUPPORT'] as const;
export type Role = (typeof roles)[number];