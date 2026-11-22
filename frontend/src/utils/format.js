export const inr = (n) => "₹" + Math.round(n ?? 0).toLocaleString("en-IN");
export const num = (n) => Math.round(n ?? 0).toLocaleString("en-IN");
export const tone = (score) => (score >= 70 ? "good" : score >= 45 ? "mid" : "low");
export const date = (iso) => new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
