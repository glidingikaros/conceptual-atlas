"""The 93 API tests carried over from the rev4 derivation, run as one unittest case each."""
import unittest

from _support import TimedCase
import test_rev4_api as rev4


class Rev4Api(TimedCase):
    pass


def _make(title, f):
    def run(self):
        c = rev4.Case()
        try:
            f(c)
        finally:
            c.done()
    run.__doc__ = title
    return run


for _n, (_title, _f) in enumerate(rev4.TESTS, 1):
    setattr(Rev4Api, f'test_{_n:03d}', _make(_title, _f))


if __name__ == '__main__':
    unittest.main()
