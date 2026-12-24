"""Edge cases for apply_decisions.apply_item.  Run: python3 test_apply_decisions.py"""
from apply_decisions import apply_item, check

FM = '+++\ntitle = "x"\nid = "x"\njsonClass = "HinduCalendarEvent"\n+++\n'
SH = 'हेडर---\nपङ्क्तिः।\n\nअन्या॥'


def t(name, body, want, sh=SH, ref='Smriti Kaustubham p.1', rr=None):
    got = apply_item(FM + body, sh, ref, rr)[len(FM):]
    check(FM + got, name)
    assert got == want, '%s\n--- got ---\n%s\n--- want ---\n%s' % (name, got, want)
    print('ok', name)


NEW = 'हेडर---  \nपङ्क्तिः।  \n\nअन्या॥  \n'
# only Timing: both sections created, the reference as Secondary
t('timing only', '\n## Timing\nT.\n',
  '\n## Timing\nT.\n\n## Shlokas\n' + NEW + '\n## References\n\n### Secondary\n- Smriti Kaustubham p.1\n')
# Comments after References: new text goes in before them, order kept
t('comments last', '\n## Timing\nT.\n\n## Shlokas\nक।  \n\n## References\n\n### Primary\n- A\n\n## Comments\nC.\n',
  '\n## Timing\nT.\n\n## Shlokas\nक।  \n\n' + NEW + '\n## References\n\n### Primary\n- A\n- Smriti Kaustubham p.1\n\n## Comments\nC.\n')
# Secondary only: the reference joins Secondary
t('secondary only', '\n## References\n\n### Secondary\n- B\n',
  '\n## Shlokas\n' + NEW + '\n## References\n\n### Secondary\n- B\n- Smriti Kaustubham p.1\n')
# Primary and Secondary: goes to Primary
t('both lists', '\n## References\n\n### Primary\n- A\n\n### Secondary\n- B\n',
  '\n## References\n\n### Primary\n- A\n- Smriti Kaustubham p.1\n\n### Secondary\n- B\n', sh='')
# bare bullets count as primary
t('bare bullets', '\n## References\n- A\n', '\n## References\n- A\n- Smriti Kaustubham p.1\n', sh='')
# replace_ref widens an existing reference in place
t('replace', '\n## References\n\n### Secondary\n- Smriti Kaustubham p.1\n',
  '\n## References\n\n### Secondary\n- Smriti Kaustubham p.1-3\n', sh='', ref='Smriti Kaustubham p.1-3',
  rr='Smriti Kaustubham p.1')
# a reference already there is not added again
t('no duplicate ref', '\n## References\n\n### Primary\n- Smriti Kaustubham p.1\n',
  '\n## References\n\n### Primary\n- Smriti Kaustubham p.1\n', sh='')
