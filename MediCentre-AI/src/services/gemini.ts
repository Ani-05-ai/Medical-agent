const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:5000";
 
export async function askHealthAssistant(query: string): Promise<string> {
  const response = await fetch(`${BACKEND_URL}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
 
  if (!response.ok) {
    throw new Error("Failed to get response from agent");
  }
 
  const data = await response.json();
  return data.output || "No response received.";
}
 
export async function draftAppointmentEmail(details: {
  doctor: string;
  patient: string;
  disease: string;
  date: string;
  time: string;
}): Promise<string> {
  const response = await fetch(`${BACKEND_URL}/draft-email`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(details),
  });
 
  if (!response.ok) {
    throw new Error("Failed to draft email");
  }
 
  const data = await response.json();
  return data.output || "No email generated.";
}