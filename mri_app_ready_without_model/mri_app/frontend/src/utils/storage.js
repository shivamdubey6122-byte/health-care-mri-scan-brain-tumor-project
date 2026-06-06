/**
 * User-specific localStorage utilities
 * Ensures each user's data is stored separately
 */

/**
 * Get a user-specific storage key
 * @param {string} key - The base key name
 * @param {string} userId - The user's ID or email
 * @returns {string} User-specific storage key
 */
export function getUserStorageKey(key, userId) {
  if (!userId) {
    console.warn("No userId provided, using generic key (data will be shared)");
    return key;
  }
  return `${key}_${userId}`;
}

/**
 * Get user-specific data from localStorage
 * @param {string} key - The base key name
 * @param {string} userId - The user's ID or email
 * @param {any} defaultValue - Default value if not found
 * @returns {any} The stored data or default value
 */
export function getUserData(key, userId, defaultValue = null) {
  if (!userId) {
    return defaultValue;
  }
  const storageKey = getUserStorageKey(key, userId);
  try {
    const data = localStorage.getItem(storageKey);
    return data ? JSON.parse(data) : defaultValue;
  } catch (error) {
    console.error(`Error reading ${storageKey}:`, error);
    return defaultValue;
  }
}

/**
 * Set user-specific data in localStorage
 * @param {string} key - The base key name
 * @param {string} userId - The user's ID or email
 * @param {any} value - The data to store
 */
export function setUserData(key, userId, value) {
  if (!userId) {
    console.warn("No userId provided, cannot save user-specific data");
    return;
  }
  const storageKey = getUserStorageKey(key, userId);
  try {
    localStorage.setItem(storageKey, JSON.stringify(value));
  } catch (error) {
    console.error(`Error saving ${storageKey}:`, error);
  }
}

/**
 * Remove user-specific data from localStorage
 * @param {string} key - The base key name
 * @param {string} userId - The user's ID or email
 */
export function removeUserData(key, userId) {
  if (!userId) return;
  const storageKey = getUserStorageKey(key, userId);
  localStorage.removeItem(storageKey);
}

/**
 * Get all storage keys for a specific user
 * @param {string} userId - The user's ID or email
 * @returns {string[]} Array of storage keys
 */
export function getUserStorageKeys(userId) {
  if (!userId) return [];
  const keys = [];
  for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i);
    if (key && key.endsWith(`_${userId}`)) {
      keys.push(key);
    }
  }
  return keys;
}

/**
 * Clear all data for a specific user
 * @param {string} userId - The user's ID or email
 */
export function clearUserData(userId) {
  if (!userId) return;
  const keys = getUserStorageKeys(userId);
  keys.forEach(key => localStorage.removeItem(key));
  console.log(`Cleared ${keys.length} storage keys for user ${userId}`);
}

