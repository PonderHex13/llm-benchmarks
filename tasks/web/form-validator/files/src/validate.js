// Sign-up form validation helpers.

export function validateEmail(value) {
  return value.includes("@") && value.length > 3;
}

export function validatePassword(value) {
  if (value.length < 8) return ["too_short"];
  if (!/[0-9]/.test(value)) return ["no_digit"];
  if (!/[A-Z]/.test(value)) return ["no_upper"];
  return [];
}

export function validateForm(form) {
  const errors = {};
  if (!validateEmail(form.email)) errors.email = "invalid";
  const pw = validatePassword(form.password);
  if (pw.length) errors.password = pw;
  return errors;
}
