(function (base, path) {
    var url = new URL(base);
    if (!url.searchParams.has('rest_route')) return base + path;
    var parts = path.split('?');
    if (parts.length > 1) {
        new URLSearchParams(parts.slice(1).join('?')).forEach(function (_, key) {
            // PHP normalizes dots and spaces in query keys to underscores.
            if (/^rest_route(?:\[|$)/.test(key.replace(/[. ]/g, '_'))) {
                throw new Error('Duplicate REST route');
            }
        });
    }
    var route = url.searchParams.get('rest_route').replace(/\/$/, '');
    url.searchParams.set('rest_route', route + (parts[0] || ''));
    var result = url.toString();
    if (parts.length > 1 && parts.slice(1).join('?')) {
        result += '&' + parts.slice(1).join('?');
    }
    return result;
})
