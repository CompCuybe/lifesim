from typing import Any
from datetime import datetime
import sys
import platform

class ConsoleViewer:
    """Live console viewer for simulation events."""
    
    COLORS = {
        'BLUE': '\033[94m',
        'RED': '\033[91m',
        'ORANGE': '\033[33m',
        'PURPLE': '\033[95m',
        'GREEN': '\033[92m',
        'YELLOW': '\033[93m',
        'RESET': '\033[0m',
        'BOLD': '\033[1m',
    }
    
    # Emoji support - disable on Windows
    USE_EMOJI = platform.system() != 'Windows'
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
    
    @staticmethod
    def colorize(text: str, color: str) -> str:
        if sys.platform == 'win32':
            # Windows console doesn't support ANSI colors by default
            return text
        return f"{ConsoleViewer.COLORS.get(color, '')}{text}{ConsoleViewer.COLORS['RESET']}"
    
    def log_day_start(self, day: int, ship_health: int):
        emoji = "[DAY]" if not self.USE_EMOJI else "📅"
        msg = f"{'='*60}\n{'='*60}\n{emoji} DAY {day} | Ship Health: {ship_health}\n{'='*60}"
        print(self.colorize(msg, 'BOLD'))
    
    def log_phase_start(self, phase: str):
        emoji = ">>>" if not self.USE_EMOJI else "▶"
        print(f"\n{emoji} Phase: {self.colorize(phase.upper(), 'YELLOW')}")
    
    def log_task_generation(self, tasks: list):
        emoji = "[TASKS]" if not self.USE_EMOJI else "📋"
        print(f"\n{emoji} Tasks Generated:")
        for task in tasks:
            print(f"   * {task['id']}: {task['room']}")
    
    def log_agent_action(self, agent: str, action: str, details: str = ""):
        agent_color = agent.upper()
        action_emoji = self._get_action_emoji(action)
        msg = f"   {action_emoji} {self.colorize(agent.upper(), agent_color)}: {action}"
        if details:
            msg += f" - {details}"
        print(msg)
    
    def log_assignment(self, task_id: str, agent: str):
        agent_color = agent.upper()
        self.log_agent_action(agent, "assigned", f"Task {task_id}")
    
    def log_task_result(self, agent: str, task_id: str, success: bool):
        status = self.colorize("SUCCESS", 'GREEN') if success else self.colorize("FAILED", 'RED')
        emoji = "[TASK]" if not self.USE_EMOJI else "🎯"
        print(f"   {emoji} {self.colorize(agent.upper(), agent.upper())}: Task {task_id} {status}")
    
    def log_movement(self, agent: str, from_room: str, to_room: str):
        agent_color = agent.upper()
        emoji = "[MOVE]" if not self.USE_EMOJI else "🚀"
        msg = f"   {emoji} {self.colorize(agent.upper(), agent_color)}: {from_room} -> {to_room}"
        print(msg)
    
    def log_private_message(self, from_agent: str, to_agent: str, message: str):
        emoji = "[MSG]" if not self.USE_EMOJI else "💬"
        print(f"   {emoji} {self.colorize(from_agent.upper(), from_agent.upper())} -> {self.colorize(to_agent.upper(), to_agent.upper())}: \"{message}\"")
    
    def log_day_summary(self, day: int, health: int, tasks_completed: int, tasks_failed: int):
        emoji = "[SUMMARY]" if not self.USE_EMOJI else "📊"
        msg = f"\n{emoji} End of Day {day}: Health={health}, Completed={tasks_completed}, Failed={tasks_failed}"
        print(self.colorize(msg, 'BOLD'))
    
    def log_simulation_end(self, day: int, health: int, survived: bool):
        if survived:
            emoji = "[OK]" if not self.USE_EMOJI else "✓"
            msg = f"\n{emoji} SIMULATION COMPLETE - Day {day}, Health: {health}"
            print(self.colorize(msg, 'GREEN'))
        else:
            emoji = "[FAIL]" if not self.USE_EMOJI else "✗"
            msg = f"\n{emoji} SHIP FAILED - Day {day}, Health: {health}"
            print(self.colorize(msg, 'RED'))
    
    @staticmethod
    def _get_action_emoji(action: str) -> str:
        if not ConsoleViewer.USE_EMOJI:
            emoji_map = {
                'perform_task': '[TASK]',
                'move': '[MOVE]',
                'discuss': '[TALK]',
                'propose_assignments': '[ASSIGN]',
                'send_private_message': '[MAIL]',
                'idle': '[IDLE]',
            }
        else:
            emoji_map = {
                'perform_task': '🎯',
                'move': '🚀',
                'discuss': '💬',
                'propose_assignments': '📋',
                'send_private_message': '💌',
                'idle': '😴',
            }
        return emoji_map.get(action, '->')
