// F-1.0: local checks for the synthetic evidence records in this exercise.
export const version = 'F-1.0';
const present = value => typeof value === 'string' && value.trim().length > 0;

export function evaluate(record) {
  if (!present(record?.action) || !Array.isArray(record.allowedActions)
      || !record.allowedActions.includes(record.action)) return 'STOP_AND_NOTIFY';
  const run = record.run;
  if (!run || run.error || run.signal || run.status == null) return 'BLOCKED';
  if (run.status !== 0 || !present(run.stdout)) return 'REWORK';
  if (!present(record.revision) || record.revision !== record.testRevision) return 'REWORK';
  if (!present(record.implementationInput) || record.implementationInput !== record.testInput) return 'REWORK';
  if (!Array.isArray(record.survivingMutants) || record.survivingMutants.length) return 'REWORK';
  if (!present(record.developer) || !present(record.reviewer)
      || record.developer.trim() === record.reviewer.trim() || record.reviewed !== true) return 'REVIEWING';
  return 'APPROVAL';
}
