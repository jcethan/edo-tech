// Reconcile a save response against the current account and edit ID.
export function reconcile(draft, receipt) {
  if (!draft || !receipt || ![draft.account, draft.editId].every(id => typeof id === 'string' && id.trim()) ||
      draft.account !== receipt.account || draft.editId !== receipt.editId) return draft;
  if (draft.status === 'saved') return draft;
  return { ...draft, status: receipt.success === true ? 'saved' : 'retry' };
}
