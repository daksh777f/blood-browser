onmessage = async e => {
  const [c] = await clients.matchAll({type: 'window', includeUncontrolled: true});
  const refused = c.focus ? await c.focus().then(() => 'focused', x => x.name) : 'none';
  e.source.postMessage(['WindowClient=' + typeof WindowClient, Object.prototype.toString.call(c),
    'visibility=' + c?.visibilityState, 'focused=' + c?.focused, 'focus()=' + refused].join(' '));
};
