from copy import deepcopy
import unittest
from review89 import compare, exception, FORWARD
from sensitivity import classify, inverse


class ReviewTests(unittest.TestCase):
    def test_sites(self):
        row=dict(params={'limit':1},events=[['helper',1,'pass','a'],['helper',2,'pass','b']])
        doc=dict(sources={'helper':{'blob':'pinned'}},rows={'key':row})
        self.assertEqual(compare(doc,doc,'key','e46')['count'],2)
        for label in ('omitted','order','source','fixture','extra'):
            changed=deepcopy(doc)
            current=changed['rows']['key']
            if label=='omitted':
                current['events'].pop()
            if label=='order':
                current['events'].reverse()
            if label=='source':
                changed['sources']['helper']['blob']='another'
            if label=='fixture':
                current['params']['limit']=True
            if label=='extra':
                current['events'].append(['helper',51,'pass','foreign site'])
            with self.assertRaises(ValueError):
                compare(doc,changed,'key','e46')

    def test_exception(self):
        event=dict(site=['test','check',203],frames=[['test','check',202]],marker=False,
                   message='rejected',error='MarkerError')
        old=dict(params={},exceptions=[dict(event,frames=[FORWARD]+event['frames'])])
        current=dict(params={},exceptions=[event])
        def bad(base):
            return dict(params={},exceptions=[dict(base['exceptions'][0],injected='message')],
                        rejected=[event['site']],outcomes=dict(setup='passed',call='failed',teardown='passed'))
        exception(old,current,bad(old),bad(current))
        for key,value in [('message','new'),('frames',[]),('marker',True)]:
            changed=dict(current,exceptions=[dict(event,**{key:value})])
            with self.assertRaises(ValueError):
                exception(old,changed,bad(old),bad(changed))
        with self.assertRaises(ValueError):
            exception(old,current,bad(old),dict(bad(current),rejected=[]))

    def test_diagnostic(self):
        with self.assertRaises(ValueError):
            classify('tblen=7>','tblen=5>')
        self.assertEqual(classify('tblen=7>','tblen=6>'),'traceback length')

    def test_source_controls(self):
        source=b"IMPORT='imp'\nOLD_BLOCK='old'\nNEW_BLOCK='new'\nNEW_BLOB='wrong'\n"
        for raw,reason in [(b'impnewold','old block'),(b'impnewnew','replacement counts'),
                           (b'impnew','input pin')]:
            with self.assertRaisesRegex(ValueError,reason):
                inverse(raw,source)
