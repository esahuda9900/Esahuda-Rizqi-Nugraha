/**
 * Workflow / status constants — pure data, no DOM.
 */
(function (root) {
  'use strict';

  var WORKFLOW_STATUSES = [
    'Draft',
    'Submitted to Warranty Admin',
    'Submitted to SDLG',
    'Claimed to SDLG',
    'SDLG Audit',
    'Approved',
    'Rejected',
    'Billing',
    'Paid',
    'Completed',
    'On Hold'
  ];

  var WORKFLOW_RANK = {};
  for (var i = 0; i < WORKFLOW_STATUSES.length; i++) {
    WORKFLOW_RANK[WORKFLOW_STATUSES[i]] = i;
  }

  var FINAL_WORKFLOW_STATUSES = {
    Approved: true,
    Rejected: true,
    Paid: true,
    Completed: true
  };

  function workflowMoveWarning(fromStatus, toStatus) {
    var from = fromStatus || 'Draft';
    var to = toStatus || 'Draft';
    if (from === to) return '';
    if (FINAL_WORKFLOW_STATUSES[from]) {
      return 'Claim saat ini sudah berstatus "' + from + '". Perubahan ke "' + to + '" adalah koreksi workflow dan akan tercatat di audit history.';
    }
    var fromRank = WORKFLOW_RANK[from];
    var toRank = WORKFLOW_RANK[to];
    if (Number.isFinite(fromRank) && Number.isFinite(toRank) && toRank < fromRank && to !== 'On Hold') {
      return 'Status akan mundur dari "' + from + '" ke "' + to + '". Pastikan ini memang koreksi workflow.';
    }
    return '';
  }

  function statusColor(s) {
    var map = {
      Draft: '#92400e',
      'Submitted to Warranty Admin': '#9a3412',
      'Submitted to SDLG': '#1d4ed8',
      'Claimed to SDLG': '#1e40af',
      'SDLG Audit': '#4338ca',
      Approved: '#065f46',
      Rejected: '#b91c1c',
      Billing: '#155e75',
      Paid: '#166534',
      Completed: '#115e59',
      'On Hold': '#6d28d9'
    };
    return map[s] || '#475569';
  }

  var api = {
    version: '1.0.0',
    WORKFLOW_STATUSES: WORKFLOW_STATUSES,
    WORKFLOW_RANK: WORKFLOW_RANK,
    FINAL_WORKFLOW_STATUSES: FINAL_WORKFLOW_STATUSES,
    workflowMoveWarning: workflowMoveWarning,
    statusColor: statusColor
  };

  root.SDLGCoreConstants = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
