from voice.parser import parse_command


def test_parse_basic_directions():
    assert parse_command('前进')['dir'] == 'forward'
    assert parse_command('后退')['dir'] == 'back'
    assert parse_command('左转')['dir'] == 'left'
    assert parse_command('右转')['dir'] == 'right'


def test_parse_stop():
    cmd = parse_command('停止')
    assert cmd['action'] == 'stop'


def test_parse_speed_percentage():
    cmd = parse_command('速度 60%')
    assert 0.59 <= cmd['speed'] <= 0.61


def test_parse_speed_float():
    cmd = parse_command('speed 0.7')
    assert 0.69 <= cmd['speed'] <= 0.71


def test_parse_faster_slower():
    assert parse_command('加速', 0.6)['speed'] > 0.6
    assert parse_command('减速', 0.6)['speed'] < 0.6