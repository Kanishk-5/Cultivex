import { en } from './en';
import { ta } from './ta';
import { hi } from './hi';
import { te } from './te';

export const translations = {
  en,
  ta,
  hi,
  te,
};

export const useTranslation = (lang) => {
  return translations[lang] || translations.en;
};
