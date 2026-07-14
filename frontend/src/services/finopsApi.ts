const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "/api/v1").replace(
  /\/$/,
  "",
);

type QueryValue = string | number | boolean | undefined | null;

function getApiBaseUrl(): string {
  if (/^https?:\/\//i.test(API_BASE_URL)) {
    return API_BASE_URL;
  }

  return `${window.location.origin}${API_BASE_URL.startsWith("/") ? API_BASE_URL : `/${API_BASE_URL}`}`;
}

function buildUrl(path: string, query?: Record<string, QueryValue>): string {
  const base = `${getApiBaseUrl()}${path.startsWith("/") ? path : `/${path}`}`;
  const url = new URL(base, window.location.origin);

  Object.entries(query ?? {}).forEach(([key, value]) => {
    if (value === undefined || value === null || value === "") {
      return;
    }
    2;

    url.searchParams.set(key, String(value));
  });

  return url.toString();
}

async function request<T = unknown>(
  path: string,
  query?: Record<string, QueryValue>,
): Promise<T> {
  try {
    const response = await fetch(buildUrl(path, query), {
      headers: {
        Accept: "application/json",
      },
      credentials: "include",
    });

    const contentType = response.headers.get("content-type") ?? "";
    const rawText = await response.text();

    let payload: unknown = {};

    if (rawText) {
      try {
        payload = JSON.parse(rawText);
      } catch {
        payload = rawText;
      }
    }

    if (!response.ok) {
      const message =
        (typeof payload === "object" &&
          payload &&
          (payload as any).error?.message) ||
        (typeof payload === "string"
          ? payload
          : `Request failed with status ${response.status}`);

      throw new Error(message);
    }

    if (
      contentType.includes("application/json") ||
      typeof payload !== "string"
    ) {
      return payload as T;
    }

    return (payload ? JSON.parse(payload as string) : {}) as T;
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }

    throw new Error("Unable to reach the API server.");
  }
}

function normalizeResponse(payload: any) {
  const data = payload?.data ?? payload;
  const pagination = payload?.pagination;
  const meta = payload?.meta;
  const requestId = meta?.request_id ?? payload?.request_id;

  if (Array.isArray(data)) {
    return Object.assign([...data], {
      data,
      pagination,
      meta,
      request_id: requestId,
    });
  }

  if (data && typeof data === "object") {
    return {
      ...data,
      data,
      pagination,
      meta,
      request_id: requestId,
    };
  }

  return {
    data,
    pagination,
    meta,
    request_id: requestId,
  };
}

export async function getFilters(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/filters", query));
}

export async function getOverview(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/overview", query));
}

export async function getTeams(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/teams", query));
}

export async function getTeamDashboard(
  teamId: string,
  query?: Record<string, QueryValue>,
) {
  return normalizeResponse(await request(`/teams/${teamId}/dashboard`, query));
}

export async function getApplications(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/applications", query));
}

export async function getApplicationDashboard(
  applicationId: string,
  query?: Record<string, QueryValue>,
) {
  return normalizeResponse(
    await request(`/applications/${applicationId}/dashboard`, query),
  );
}

export async function getResources(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/resources", query));
}

export async function getResourceDetail(
  resourceId: string,
  query?: Record<string, QueryValue>,
) {
  return normalizeResponse(await request(`/resources/${resourceId}`, query));
}

export async function getOptimizationSummary(
  query?: Record<string, QueryValue>,
) {
  return normalizeResponse(await request("/optimization/summary", query));
}

export async function getOptimizationOpportunities(
  query?: Record<string, QueryValue>,
) {
  return normalizeResponse(await request("/optimization/opportunities", query));
}

export async function getForecastCost(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/forecasts/cost", query));
}

export async function getAnomalies(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/anomalies", query));
}

export async function getAnomalySummary(query?: Record<string, QueryValue>) {
  return normalizeResponse(await request("/anomalies/summary", query));
}
