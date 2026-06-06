import API_URL from "./config";

export async function askHealthQuestion(question) {
  try {
    const response = await fetch(`${API_URL}/chat/health`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "Failed to get response");
    }

    return await response.json();
  } catch (error) {
    console.error("Error asking health question:", error);
    if (error.message.includes("Failed to fetch") || error.message.includes("NetworkError")) {
      throw new Error("Cannot connect to server. Make sure backend is running on http://localhost:8000");
    }
    throw error;
  }
}

export async function predictMRI(file) {
  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch(`${API_URL}/predict`, {
      method: "POST",
      body: formData,
    });

    if (!res.ok) {
      // Try to get error details from response
      let errorMessage = `Server error: ${res.status}`;
      try {
        const errorData = await res.json();
        errorMessage = errorData.detail || errorData.message || errorMessage;
      } catch (e) {
        // If response is not JSON, use status text
        errorMessage = res.statusText || errorMessage;
      }
      throw new Error(errorMessage);
    }

    return res.json();
  } catch (err) {
    // Handle network errors
    if (err.message.includes("Failed to fetch") || err.message.includes("NetworkError")) {
      throw new Error("Cannot connect to server. Make sure backend is running on http://localhost:8000");
    }
    throw err;
  }
}
