onmessage = async e => {
  const all = await clients.matchAll({type: 'window', includeUncontrolled: true});
  const c = all[0];
  e.source.postMessage(['WindowClient=' + typeof WindowClient, Object.prototype.toString.call(c), 'focus=' + typeof c?.focus, 'navigate=' + typeof c?.navigate].join(' '));
};
