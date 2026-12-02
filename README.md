# six-seven

Type `67`. Two hands do the 6-7 juggle in your terminal, the big **6** and **7**
bob up and down in rave colours, and it's gone after 5 seconds.

Pure Python standard library (`curses`), no dependencies. Original ASCII art.

Yes, `67` is a real command name: the shell looks up any file on `PATH`,
digits included.

## Install

```bash
pipx install git+https://github.com/mostodont01/six-seven
# or from a clone
git clone https://github.com/mostodont01/six-seven && ln -s "$PWD/six-seven/67" ~/.local/bin/67
```

## Usage

```
67              # 5 s of six seven
67 -d 20        # 20 s
67 -f           # forever, q / Esc / Ctrl+C to quit
67 -a           # ASCII only (automatic on non-UTF-8 terminals)
67 --no-color
```

Also triggered by typing `67` inside any [larp](https://github.com/mostodont01/larp) scene.

## Development

```bash
pip install -e . pytest
pytest
```
