(function (apiFetch, join, base) {
    apiFetch.use(function (options, next) {
        var path = options.path;
        if (typeof path !== 'string' || !/^\/drivehub\/v1(?:\/|\?|$)/.test(path)) {
            return next(options);
        }
        var updated = Object.assign({}, options, {
            url: join(base, path.slice('/drivehub/v1'.length))
        });
        delete updated.path;
        return next(updated);
    });
})
