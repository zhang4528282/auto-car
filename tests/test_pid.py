from navigation.pid import PIDController


def test_pid_basic():
    pid = PIDController(kp=1.0, ki=0.1, kd=0.01)
    out1 = pid.update(1.0, dt=0.1)
    out2 = pid.update(0.5, dt=0.1)
    assert isinstance(out1, float)
    assert isinstance(out2, float)
