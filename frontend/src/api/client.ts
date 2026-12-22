export async function request<T>(
  path: string,
  signal: AbortSignal,
  body?: string | FormData,
): Promise<T> {
  const timer = new AbortController();
  const timeout = window.setTimeout(() => timer.abort(), 18000);
  try {
    const response = await fetch("/api/v1/" + path, {
      method: body ? "POST" : "GET",
      headers:
        typeof body === "string"
          ? { "Content-Type": "application/json" }
          : undefined,
      body,
      signal: AbortSignal.any([signal, timer.signal]),
      cache: "no-store",
    });
    const data = await response.json().catch(() => null);
    if (!response.ok || !data) {
      throw new Error(
        typeof data?.detail === "string"
          ? data.detail
          : "The local API did not return a result. Check that it is running.",
      );
    }
    return data as T;
  } catch (error) {
    if (timer.signal.aborted)
      throw new Error(
        "The request timed out. Check the local API and try again.",
        { cause: error },
      );
    if (error instanceof TypeError)
      throw new Error(
        "Could not reach the local API. Check that it is running.",
        { cause: error },
      );
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}
