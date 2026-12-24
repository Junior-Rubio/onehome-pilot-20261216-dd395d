"""OneHome branding only. No modification of authentication or access permissions."""
from pathlib import Path
import re


def replace_one(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Ancora inesperada: {old!r} ({text.count(old)} ocorrencias)')
    return text.replace(old, new, 1)


def plan(root, icon):
    root = root.resolve()
    config = 'libs/hbb_common/src/config.rs'
    home = 'flutter/lib/desktop/pages/desktop_home_page.dart'
    rc = 'flutter/windows/runner/Runner.rc'
    icons = ['flutter/windows/runner/resources/app_icon.ico', 'res/icon.ico']
    paths = [config, home, rc, *icons]
    if not icon.startswith(b'\x00\x00\x01\x00') or len(icon) < 22:
        raise ValueError('Icone invalido')
    original = {}
    for rel in paths:
        p = root / rel
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root):
            raise ValueError(f'Arquivo inesperado: {rel}')
        original[rel] = p.read_bytes()
    result = {}
    def edit(rel, fn):
        raw = original[rel]
        txt = fn(raw.decode('utf-8').replace('\r\n','\n'))
        result[rel] = (txt.replace('\n','\r\n') if b'\r\n' in raw else txt).encode('utf-8')
    edit(config, lambda t: replace_one(t, 'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());', 'pub static ref APP_NAME: RwLock<String> = RwLock::new("OneHome".to_owned());'))
    edit(rc, lambda t: replace_one(replace_one(t, 'VALUE "FileDescription", "RustDesk Remote Desktop"', 'VALUE "FileDescription", "OneHome Remote Desktop (RustDesk)"'), 'VALUE "ProductName", "RustDesk"', 'VALUE "ProductName", "OneHome"'))
    def header(t):
        pattern = r'(?m)^([ \t]*)child: loadLogo\(\),[ \t]*$'
        lines = ["child: const Column(", "  mainAxisSize: MainAxisSize.min,", "  children: [", "    Icon(Icons.home_rounded, size: 38, color: Color(0xFF167C72)),", "    Text('OneHome 2.2', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w700)),", "    Text('Duas casas. Uma só conexão.', textAlign: TextAlign.center, style: TextStyle(fontSize: 11)),", "    Text('Base RustDesk / AGPL-3.0', textAlign: TextAlign.center, style: TextStyle(fontSize: 10)),", "  ],", "),"]
        out,n = re.subn(pattern,lambda m: '\n'.join(m.group(1)+x for x in lines),t)
        if n != 1: raise ValueError(f'Ancora do logotipo: {n}')
        return out
    edit(home, header)
    for rel in icons: result[rel]=icon
    return original, result


def apply(root, icon):
    original,result=plan(root,icon)
    written=[]
    try:
        for rel,data in result.items():
            written.append(rel)
            (root/rel).write_bytes(data)
    except OSError:
        for rel in written: (root/rel).write_bytes(original[rel])
        raise
    print('OneHome: marca aplicada. Autenticacao, criptografia e consentimento mantidos.')

if __name__ == '__main__':
    apply(Path.cwd(), Path(__file__).with_name('onehome.ico').read_bytes())
