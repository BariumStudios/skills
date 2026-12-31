# Barium skills

Agent skills for [Barium](https://bariumstudios.com), a browser-based studio for scenes that move through time on a 3D globe. Describe a scene, and your AI agent builds it.

They follow the open [Agent Skills](https://agentskills.io) format, so they work in Claude Code, Codex, Cursor and other agents that support it.

**[See an example](https://bariumstudios.com/share/ff8d0251-5ccd-4a55-972b-7ef82e1bfcba)**: Lindbergh's 1927 flight from New York to Paris in about 75 seconds, built with the skill. Its source is in [examples/lindbergh-1927](examples/lindbergh-1927).

## Skills

| Skill | What it does |
|---|---|
| [barium-scenes](skills/barium-scenes) | Plans a scene, writes it as CZML, checks it for anything a save would lose, and builds it in Barium with camera views, widgets and an event log |

## Install

**Most agents**, with [the skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add BariumStudios/skills
```

**Claude Code**, as a plugin. Run both: the first adds this repository as a source, the second installs the plugin from it.

```
/plugin marketplace add BariumStudios/skills
```

```
/plugin install bariumstudios@barium-skills
```

**By hand**: copy `skills/barium-scenes` into your agent's skills folder, such as `~/.claude/skills/` for Claude Code.

## Use

Ask for what you want to see:

- "Make me a scene in Barium of Lindbergh's 1927 flight from New York to Paris. It should play in about a minute, with a speedometer and the big moments popping up as it goes."
- "Here's a CSV from a drifting buoy. Show its track in Barium with the sea temperature."
- "In Barium, show a wildfire perimeter growing over 6 hours, from yellow to red."

You need:

- **Python 3.9 or later**, for the script that checks the scene. It uses only the standard library.
- **A browser your agent can control**, such as Claude in Chrome or Playwright, for the agent to build the scene in Barium. Without one, it writes the file and tells you how to import it.
- **A Barium account** to save or share. You sign in yourself; the skill tells the agent never to ask for your password.

Agents make mistakes. Check facts and dates before you share a scene, and ask the agent which ones it estimated.

## Contributing

Issues and pull requests are welcome. Say what you asked for, which agent you used, and what came out. The test prompts are in [evals](evals).

## License

[MIT](LICENSE). This covers the skills in this repository, not the Barium application, its name or its logo.
