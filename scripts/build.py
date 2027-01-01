#!/usr/bin/env python3
"""Builds the site into _site/.

  python3 -I scripts/build.py <eider-lang checkout> <eider-playground checkout>

The home page is site/, with the programs of examples/ and what Eider says about them put in. The docs are
eider-doc's, made from the checkout by the installed toolchain; the playground is copied, with that checkout's compiler.
`eider` and `eider-doc` have to be on the PATH, and node."""
import html, os, re, shutil, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, '_site')
KW = 'fn let mut for in if else match return uses import internal private type trait impl test assert while loop break continue true false inout'.split()

def color(src):
    def one(m):
        t, kind = m.group(0), m.lastgroup
        e = html.escape(t, quote=False)
        if kind == 'w': kind = 'kw' if t in KW else 'ty' if t[0].isupper() or re.fullmatch(r'[iuf]\d+|bool|str|usize', t) else None
        return f'<span class="{kind}">{e}</span>' if kind else e
    return re.sub(r'(?P<co>//[^\n]*)|(?P<st>"(?:\\.|[^"\\])*")|(?P<w>[A-Za-z_]\w*)|(?P<nu>\b\d+\b)|(?P<x>[^\w"/]+|.)', lambda m: one(m) if m.lastgroup != 'x' else html.escape(m.group(0), quote=False), src)

def marks(said):
    t = html.escape(said, quote=False)
    t = re.sub(r'^(error(?:\[\w+\])?:?)', r'<span class="bad">\1</span>', t, flags=re.M)
    t = t.replace('... ok', '... <span class="good">ok</span>').replace('... FAILED', '... <span class="bad">FAILED</span>')
    return re.sub(r'^(  (?:help|fix):)', r'<span class="good">\1</span>', t, flags=re.M)

def example(m):
    name, verb = m.group(1), m.group(2)
    src = open(f'{root}/examples/{name}.ei').read()
    r = subprocess.run(['eider', verb, name + '.ei'], cwd=f'{root}/examples', capture_output=True, text=True)
    said = (r.stdout + r.stderr).rstrip()
    want = open(f'{root}/examples/{name}.txt').read().rstrip()
    if said != want: sys.exit(f'examples/{name}.ei: Eider now says\n{said}\n\nexamples/{name}.txt has\n{want}')
    return f'<pre tabindex="0"><code>{color(src.rstrip())}</code></pre>\n<pre class="out" tabindex="0"><code><span class="cmd">$ eider {verb} {name}.ei</span>{marks(said)}</code></pre>'

def duck():
    t = open(f'{root}/site/mark.svg').read()
    t = re.sub(r'<svg [^>]*>', '<svg class="duck" viewBox="0 0 128 128">', t).replace('fill="#0E1620"', 'class="cap"')
    if 'class="cap"' not in t: sys.exit('site/mark.svg has no cap in #0E1620')
    return t.strip()

def install_tabs(home, docs):
    """Getting started has the home page's ways to install, in place of the plain ones that its Markdown has"""
    tabs = re.search(r'<!-- install -->\n(.*?)\s*<!-- /install -->', home, re.S).group(1)
    tabs = re.sub(r'\s*<h4>Run a first program</h4>\s*<pre.*?</pre>', '', tabs, flags=re.S)  # (the page's next section)
    p = f'{docs}/guide/getting-started.html'
    t, n = re.subn(r'(<h2 id="install">Install</h2>\n).*?(?=<p><a href="../tooling/eider.html">The Eider command</a>)', lambda m: m.group(1) + tabs + '\n', open(p).read(), count=1, flags=re.S)
    if n != 1: sys.exit(f'{p}: no section "Install" that ends with a paragraph about the Eider command')
    t = t.replace('</head>', '<link rel="stylesheet" href="/install.css">\n</head>', 1).replace('</body>', '<script src="/home.js" defer></script>\n</body>', 1)
    open(p, 'w').write(t)

def main():
    lang, play = map(os.path.abspath, sys.argv[1:3])
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(f'{root}/site', out, ignore=shutil.ignore_patterns('docs.css'))
    page = open(f'{out}/index.html').read()
    page = re.sub(r'<!-- example (\w+) (\w+) -->', example, page).replace('<!-- duck -->', duck()).replace('<!-- version -->', open(f'{lang}/VERSION').read().strip())
    open(f'{out}/index.html', 'w').write(page)
    subprocess.run(['eider-doc', 'build', '--out', f'{out}/docs', '--title', 'Eider', '--repo-url', 'https://github.com/eider-lang/eider-lang/blob/main'], cwd=lang, check=True)
    with open(f'{out}/docs/style.css', 'a') as f: f.write(open(f'{root}/site/docs.css').read())
    install_tabs(page, f'{out}/docs')
    n = 0
    for d, _, fs in os.walk(f'{out}/docs'):
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.join(d, f); t = open(p).read()
            t2 = t.replace('</head>', '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n</head>', 1)
            t2, k = re.subn(r'(<a class="brand" href=")[^"]*"', r'\1/"', t2, count=1)
            if k != 1: sys.exit(f'{p}: no brand link (eider-doc changed)')
            open(p, 'w').write(t2); n += 1
    shutil.copytree(play, f'{out}/.play', ignore=shutil.ignore_patterns('.git', 'node_modules'))
    subprocess.run(['node', 'scripts/bundle.mjs', lang], cwd=f'{out}/.play', check=True)
    shutil.move(f'{out}/.play/site', f'{out}/play'); shutil.rmtree(f'{out}/.play')
    for p in ('', 'apps/', 'bao/'):
        for h in set(re.findall(r'(?:href|src|srcset)="(/[^"#]*)', open(f'{out}/{p}index.html').read())) - {'/registry/'}:  # (eider-lang/registry's own site)
            if not os.path.exists(out + h): sys.exit(f'/{p} links to {h}, which is not there')
    print(f'_site: the home page, {n} pages of docs, the playground')
main()
