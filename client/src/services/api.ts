import { API_URL } from '@/utils/config';

export const getShopBySlug = async (slug: string) => {
  try {
    const res = await fetch(`${API_URL}/api/shop/${slug}`);
    if (!res.ok) throw new Error('Failed to fetch shop data');
    return await res.json();
  } catch (error) {
    console.error("API Error:", error);
    return null;
  }
};