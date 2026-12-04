import { afterEach, expect, test } from 'vitest';
import { loadFromStorage, saveToStorage } from './utils';

const key = 'browser-storage-test';

afterEach(() => localStorage.removeItem(key));

test('loads the default for a missing key and restores a saved browser preference', () => {
  const defaults = { theme: 'light' };
  const preference = { theme: 'dark' };

  expect(loadFromStorage(key, defaults)).toEqual(defaults);
  expect(saveToStorage(key, preference)).toBe(true);
  expect(loadFromStorage(key, defaults)).toEqual(preference);
});
