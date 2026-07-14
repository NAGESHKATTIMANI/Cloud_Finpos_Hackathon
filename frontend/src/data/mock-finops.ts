import {
  getOverview,
  getTeams,
  getTeamDashboard,
  getApplications,
  getApplicationDashboard,
  getResources,
  getResourceDetail,
  getOptimizationSummary,
  getOptimizationOpportunities,
  getForecastCost,
  getAnomalies,
  getAnomalySummary,
  getFilters,
} from "../services/finopsApi";

export const getOverviewData = getOverview;
export const getExecutiveOverviewData = getOverview;
export const getDashboardOverviewData = getOverview;

export const getTeamExplorerData = getTeams;
export const getTeamListData = getTeams;
export const getTeamsData = getTeams;

export const getTeamDashboardData = getTeamDashboard;

export const getApplicationDashboardData = getApplicationDashboard;
export const getApplicationsData = getApplications;
export const getApplicationListData = getApplications;

export const getResourcesData = getResources;
export const getResourceListData = getResources;
export const getResourceDetailData = getResourceDetail;

export const getOptimizationSummaryData = getOptimizationSummary;
export const getOptimizationOpportunitiesData = getOptimizationOpportunities;

export const getForecastData = getForecastCost;
export const getForecastCostData = getForecastCost;

export const getAnomaliesData = getAnomalies;
export const getAnomalySummaryData = getAnomalySummary;

export const getFilterMetadata = getFilters;

export default {
  getOverviewData,
  getExecutiveOverviewData,
  getDashboardOverviewData,
  getTeamExplorerData,
  getTeamListData,
  getTeamsData,
  getTeamDashboardData,
  getApplicationDashboardData,
  getApplicationsData,
  getApplicationListData,
  getResourcesData,
  getResourceListData,
  getResourceDetailData,
  getOptimizationSummaryData,
  getOptimizationOpportunitiesData,
  getForecastData,
  getForecastCostData,
  getAnomaliesData,
  getAnomalySummaryData,
  getFilterMetadata,
};
