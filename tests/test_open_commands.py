import pytest
from unittest.mock import patch, MagicMock
import pc_control
import voice_thread
import queue

def test_open_anything_desktop_folder():
    """Verify 'space', 'b space', 'p space' find the desktop folder 'P Space'."""
    with patch("pc_control._launch_path") as mock_launch:
        # 'space' matches 'P Space' via word-subset
        res1 = pc_control.open_anything("space")
        assert "Opening folder 'P Space'" in res1
        mock_launch.assert_called()

        # 'b space' matches 'P Space' via fuzzy/phonetic match
        res2 = pc_control.open_anything("b space")
        assert "Opening folder 'P Space'" in res2

        # 'p space' matches 'P Space' directly
        res3 = pc_control.open_anything("p space")
        assert "Opening folder 'P Space'" in res3


def test_open_anything_nonexistent():
    """Verify non-existent target truthfully reports not found instead of falsely claiming success."""
    res = pc_control.open_anything("completely_fake_nonexistent_item_404")
    assert res == "I couldn't find an application, folder, or file named 'completely_fake_nonexistent_item_404' on your PC."


def test_open_anything_web_and_apps():
    """Verify built-in apps and web services are correctly handled."""
    with patch("webbrowser.open_new_tab") as mock_web, \
         patch("pc_control._launch_path"), \
         patch("os.system"):
        
        res_yt = pc_control.open_anything("youtube")
        assert "Opening Youtube" in res_yt

        res_np = pc_control.open_anything("notepad")
        assert "Opening Notepad" in res_np

        res_dl = pc_control.open_anything("downloads")
        assert "Downloads folder" in res_dl


def test_handle_pc_command_routing():
    """Verify handle_pc_command routes 'open ...' through open_anything."""
    with patch("pc_control._launch_path"):
        res_space = pc_control.handle_pc_command("open space")
        assert "Opening folder 'P Space'" in res_space

        res_b_space = pc_control.handle_pc_command("open b space")
        assert "Opening folder 'P Space'" in res_b_space

        res_fake = pc_control.handle_pc_command("open fakeapp123")
        assert res_fake == "I couldn't find an application, folder, or file named 'fakeapp123' on your PC."


def test_voice_thread_open_truthful():
    """Verify voice_thread returns truthful message for non-existent apps rather than 'Opening fakeapp123.'"""
    thread = voice_thread.VoiceAssistantThread.__new__(voice_thread.VoiceAssistantThread)
    thread.running = False
    thread.generation_id = 0
    thread.speech_queue = queue.Queue()
    thread.audio_queue = queue.Queue()
    thread.speech_worker = voice_thread.SpeechQueueWorker(thread.speech_queue, thread.audio_queue)
    import collections
    thread._spoken_phrases = collections.deque(maxlen=20)
    thread.chat_history = []
    thread._awake_until = 0.0
    thread._STAY_AWAKE_SECS = 8

    with patch("pc_control._launch_path"):
        res = thread.process_assistant_logic("open fakeapp123")
        assert "couldn't find" in res
        assert "fakeapp123" in res

