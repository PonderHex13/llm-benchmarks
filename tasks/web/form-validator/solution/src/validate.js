// Sign-up form validation helpers.

export function validateEmail(value) {
  const v = String(value).trim();
  if (/\s/.test(v)) return false;
  const parts = v.split("@");
  if (parts.length !== 2) return false;
  const [local, domain] = parts;
  return local.length > 0 && domain.includes(".") && !domain.startsWith(".") && !domain.endsWith(".");
}

export function validatePassword(value) {
  const errors = [];
  if (value.length < 10) errors.push("too_short");
  if (!/[0-9]/.test(value)) errors.push("no_digit");
  if (!/[A-Z]/.test(value)) errors.push("no_upper");
  if (!/[a-z]/.test(value)) errors.push("no_lower");
  return errors;
}

export function validatePhone(value) {
  const v = String(value).replace(/[\s\-()]/g, "");
  return /^\+\d{8,15}$/.test(v) ? v : null;
}

export function validateForm(form) {
  const errors = {};
  if (!validateEmail(form.email)) errors.email = "invalid";
  const pw = validatePassword(form.password);
  if (pw.length) errors.password = pw;
  return errors;
}
