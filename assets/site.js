(function () {
    var q = function (s, r) { return (r || document).querySelector(s) },
        qa = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)) };

    document.body.classList.add('page-enter');

    var burger = q('.burger'), nav = q('#nav');
    if (burger && nav) {
        burger.addEventListener('click', function () {
            var open = nav.classList.toggle('open');
            burger.setAttribute('aria-expanded', open);
            document.body.classList.toggle('menu-open', open);
        });
        qa('.subtoggle').forEach(function (toggle) {
            toggle.addEventListener('click', function () {
                var li = toggle.parentNode, open = li.classList.toggle('open');
                toggle.setAttribute('aria-expanded', open);
            });
        });
        qa('#nav a').forEach(function (link) {
            link.addEventListener('click', function () {
                nav.classList.remove('open');
                burger.setAttribute('aria-expanded', 'false');
            });
        });
    }

    var path = window.location.pathname.replace(/\/+$/, '') || '/';
    qa('#nav a[href]').forEach(function (link) {
        var target = link.getAttribute('href');
        if (!target || target.charAt(0) === '#') return;
        var resolved = new URL(target, window.location.href).pathname.replace(/\/+$/, '') || '/';
        if (resolved === path) link.classList.add('active');
    });

    var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduceMotion && 'IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12, rootMargin: '0px 0px -32px 0px' });
        qa('main > section, .blog-card, .google-review, .fgrid > div, .fbot').forEach(function (el) {
            el.classList.add('reveal');
            observer.observe(el);
        });
        document.body.classList.add('motion-ready');
    }

    qa('.gal').forEach(function (g) {
        var d = q('dialog.lb', g.parentNode), im = d && q('img', d);
        g.addEventListener('click', function (e) {
            var bt = e.target.closest('button');
            if (!bt || !d || !im) return;
            im.src = bt.dataset.full;
            im.alt = q('img', bt).alt;
            d.showModal();
        });
        if (d) d.addEventListener('click', function (e) { if (e.target !== im) d.close(); });
    });

    var header = q('.hdr'), progress = q('.scroll-progress span'), backTop = q('.back-to-top');
    function onScroll() {
        var y = window.scrollY || document.documentElement.scrollTop;
        if (header) header.classList.toggle('scrolled', y > 12);
        if (backTop) backTop.classList.toggle('visible', y > 650);
        if (progress) {
            var max = document.documentElement.scrollHeight - window.innerHeight;
            progress.style.width = (max > 0 ? Math.min(100, y / max * 100) : 0) + '%';
        }
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    if (backTop) backTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' }); });

    qa('a[href]').forEach(function (link) {
        var url;
        try { url = new URL(link.getAttribute('href'), window.location.href); } catch (_) { return; }
        if (url.origin !== window.location.origin || link.target === '_blank') return;
        link.addEventListener('click', function (e) {
            if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
            if (reduceMotion) return;
            e.preventDefault();
            document.body.classList.add('page-exit');
            window.setTimeout(function () { window.location.href = url.href; }, 180);
        });
    });

    function wireAppointmentForm(form) {
        var status = q('.msg', form);
        form.addEventListener('submit', function (ev) {
            ev.preventDefault();
            qa('.err', form).forEach(function (x) { x.remove(); });
            qa('[aria-invalid="true"]', form).forEach(function (x) { x.removeAttribute('aria-invalid'); });
            var ok = true;
            function bad(el, text) {
                ok = false;
                if (el) {
                    var span = document.createElement('span');
                    span.className = 'err';
                    span.textContent = text;
                    el.parentNode.appendChild(span);
                }
                if (el) el.setAttribute('aria-invalid', 'true');
            }
            var nameEl = form.name;
            var phoneEl = form.phone;
            var emailEl = form.email;
            var name = (nameEl ? nameEl.value : '').trim();
            if (name.length < 2) bad(nameEl, 'Please enter your full name.');
            var digits = (phoneEl.value || '').replace(/\D/g, '');
            if (!/^[6-9]\d{9}$/.test(digits)) bad(phoneEl, 'Please enter a valid 10-digit mobile number.');
            if (!emailEl.value.trim()) bad(emailEl, 'Please enter your email address.');
            else if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(emailEl.value.trim())) bad(emailEl, 'Please enter a valid email address.');
            if (!ok) {
                if (status) { status.className = 'msg err'; status.textContent = 'Please correct the highlighted fields.'; }
                return;
            }
            var d = {
                name: name,
                phone: phoneEl.value.trim(),
                email: emailEl.value.trim(),
                service: form.service ? form.service.value : '',
                message: form.message ? form.message.value.trim() : ''
            };
            var endpoint = document.body.dataset.endpoint;
            function launchChannels() {
                var lines = ['Appointment enquiry', 'Name: ' + d.name, 'Phone: ' + d.phone, 'Email: ' + d.email];
                if (d.service) lines.push('Service: ' + d.service);
                if (d.message) lines.push('Message: ' + d.message);
                var text = lines.join('\n');
                var clinicEmail = String(document.body.dataset.email || '').trim();
                if (clinicEmail) {
                    var gmailUrl = 'https://mail.google.com/mail/?view=cm&fs=1&to=' + encodeURIComponent(clinicEmail) +
                        '&su=' + encodeURIComponent('New appointment enquiry - ' + d.name) + '&body=' + encodeURIComponent(text);
                    window.open(gmailUrl, '_blank', 'noopener');
                }
                var waNumber = String(document.body.dataset.wa || '').replace(/\D/g, '');
                window.location.href = 'https://wa.me/' + waNumber + '?text=' + encodeURIComponent(text);
            }
            if (endpoint) {
                fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(d) })
                    .then(function (r) { if (!r.ok) throw 0; form.reset(); if (status) { status.className = 'msg ok'; status.textContent = 'Thank you. Your appointment enquiry has been sent.'; } })
                    .catch(function () { if (status) { status.className = 'msg err'; status.textContent = 'Sorry, the enquiry could not be sent. Please call the clinic.'; } });
            } else {
                launchChannels();
            }
        });
    }

    var mainForm = q('#book');
    if (mainForm) wireAppointmentForm(mainForm);
})();
