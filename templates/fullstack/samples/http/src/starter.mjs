// Adapter contract: supply an already verified server principal, never a request body.
export async function readTask(id, principal, repository) {
  const headers = { 'Cache-Control': 'private, no-store' };
  const problem = (status, title) => Response.json({ status, title }, {
    status, headers: { ...headers, 'Content-Type': 'application/problem+json',
      ...(status === 401 ? { 'WWW-Authenticate': 'Bearer' } : {}) },
  });
  if (!principal) return problem(401, 'Sign in required');
  const { tenant, subject } = principal;
  if (![tenant, subject].every(value => typeof value === 'string' && value.trim())
      || principal.canRead !== true) return problem(403, 'Access denied');
  if (typeof id !== 'string' || !/^[a-z0-9-]{1,48}$/.test(id)) return problem(400, 'Invalid task id');
  try {
    const task = await repository.find({ tenant, subject, id });
    if (!task || task.tenant !== tenant || task.owner !== subject || task.id !== id) {
      return problem(404, 'Task not found');
    }
    if (typeof task.title !== 'string') return problem(503, 'Task unavailable');
    return Response.json({ id, title: task.title }, { headers });
  } catch {
    return problem(503, 'Task unavailable');
  }
}
