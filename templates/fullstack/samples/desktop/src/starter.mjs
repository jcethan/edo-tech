// Host code supplies a trusted window's capabilities and its own document map.
export function openDocument(capabilities, documentId) {
  if (!(capabilities instanceof Map) || typeof documentId !== 'string'
      || !/^[a-z0-9-]{1,48}$/.test(documentId) || !capabilities.has(documentId)) {
    throw new Error('Document not available');
  }
  return capabilities.get(documentId)();
}
