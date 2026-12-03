"""Rebuild the editable UI without touching data or server configuration."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
css='\n'.join((HERE/name).read_text() for name in ('adjust.css','workspace.css','layout-controls.css'))
js='\n'.join((HERE/name).read_text() for name in ('layout-state.js','layout-drag.js','settings.js','workspace.js'))
source=(HERE/'base.html').read_text()
source=source.replace('<div class="os" id="os"', '<style>'+css+'</style>\n<div class="os" id="os"',1)
(HERE.parent/'index.html').write_text(source+'\n<script>'+js+'</script>\n')
