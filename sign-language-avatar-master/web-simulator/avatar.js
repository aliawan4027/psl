const Avatar = (() => {
    let _config = {};
    let _dictionary = {};
    const _wordSet = new Set();
    let _stopRequested = false;

    // Queue used for sequential multi-sign playback
    let _queue = [];
    let _queueCallbacks = {};
    let _queueIndex = 0;
    let _playing = false;

    const ready = fetch('avatar.json')
        .then(r => r.json())
        .then(cfg => {
            Object.assign(_config, cfg);
            return fetch(cfg.dictionary || 'dictionary.json');
        })
        .then(r => r.json())
        .then(data => {
            _dictionary = data;
            for (const cat in data) {
                data[cat].forEach(w => _wordSet.add(w));
            }
            // Hook into animidle to drive sequential playback
            CWASA.addHook('animidle', _onAnimIdle);
        });

    /** Called by CWASA when the current animation finishes. */
    function _onAnimIdle() {
        if (!_playing || _stopRequested) {
            _playing = false;
            return;
        }
        _queueIndex++;
        _advanceQueue();
    }

    function _advanceQueue() {
        if (_stopRequested || _queueIndex >= _queue.length) {
            _playing = false;
            if (!_stopRequested && _queueCallbacks.onDone) _queueCallbacks.onDone();
            return;
        }
        const gloss = _queue[_queueIndex];
        if (_queueCallbacks.onSign) _queueCallbacks.onSign(gloss, _queueIndex, _queue.length);
        CWASA.playSiGMLURL(new URL('sigml/' + gloss + '.sigml', window.location.href).href);
    }

    function _findGlosses(input) {
        const tokens = input.trim().split(/\s+/).filter(Boolean);
        const glosses = [];
        for (let i = 0; i < tokens.length; i++) {
            for (let len = 2; len >= 1; len--) {
                if (i + len <= tokens.length) {
                    const candidate = tokens.slice(i, i + len).join(' ');
                    if (_wordSet.has(candidate)) {
                        glosses.push(candidate);
                        i += len - 1;
                        break;
                    }
                }
            }
        }
        return glosses;
    }

    function sign(text, callbacks = {}) {
        _stopRequested = false;
        const glosses = _findGlosses(text);
        if (glosses.length === 0) {
            if (callbacks.onNoMatch) callbacks.onNoMatch();
            return;
        }
        _queue = glosses;
        _queueCallbacks = callbacks;
        _queueIndex = 0;
        _playing = true;
        if (callbacks.onSign) callbacks.onSign(glosses[0], 0, glosses.length);
        CWASA.playSiGMLURL(new URL('sigml/' + glosses[0] + '.sigml', window.location.href).href);
    }

    function signSiGML(sigml, callbacks = {}) {
        _stopRequested = false;
        _playing = false;
        if (!sigml) {
            if (callbacks.onError) callbacks.onError('no sigml provided');
            return;
        }
        CWASA.playSiGMLText(sigml);
        if (callbacks.onSign) callbacks.onSign();
        // Listen for completion via animidle hook (registered in ready)
        const onDone = callbacks.onDone;
        if (onDone) {
            CWASA.addHook('animidle', function _once() {
                // Remove this one-shot listener by overwriting with no-op
                // (CWASA hooks accumulate; use a flag guard instead)
                if (!_stopRequested) onDone();
            });
        }
    }

    function stop() {
        _stopRequested = true;
        _playing = false;
        _queue = [];
    }

    return {
        ready,
        sign,
        signSiGML,
        stop,
        get config()     { return _config; },
        get dictionary() { return _dictionary; },
        get wordSet()    { return _wordSet; },
    };
})();
