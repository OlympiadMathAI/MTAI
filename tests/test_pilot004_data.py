import json
import hashlib
from pathlib import Path
import tempfile
import unittest

from prepare_data import problem_id
from scripts.prepare_pilot004_data import (
    assert_disjoint, bind_reviews, category_tags, encode_example, freeze,
    lexical_fingerprint, select_reviewed_math, select_reviewed_training, text_hash,
    supplementary_category, load_training_inputs,
    formal_demo_exclusions, assert_no_formal_overlap,
)


def candidate(index=0, category='cases', problem='Find all real solutions of x squared equals four.'):
    solution='The equation factors as (x-2)(x+2)=0, so the complete set of real solutions is {-2,2}.'
    return {'id':problem_id(problem),'problem':problem,'solution':solution,
            'problem_sha256':text_hash(problem),'solution_sha256':text_hash(solution),
            'candidate_index':index,'category':category}


def grade(row, **changes):
    result={key:row[key] for key in ('id','candidate_index','problem_sha256','solution_sha256')}
    result.update(status='accepted',rationale='Both real roots are obtained by complete factorization; no domain restrictions are omitted.',
                  flags=[],read_full_response=True,category_confirmed=True)
    result.update(changes)
    return result


class ReviewBinding(unittest.TestCase):
    def test_changed_solution_review_is_rejected(self):
        row=candidate()
        with self.assertRaisesRegex(ValueError,'hash'):
            bind_reviews([grade(row,solution_sha256='0'*64)],[row])

    def test_missing_full_read_and_partial_coverage_are_rejected(self):
        row=candidate()
        with self.assertRaisesRegex(ValueError,'Full'):
            bind_reviews([grade(row,read_full_response=False)],[row])
        with self.assertRaisesRegex(ValueError,'Every'):
            bind_reviews([],[row])

    def test_duplicate_review_cannot_inflate_acceptance(self):
        row=candidate()
        with self.assertRaisesRegex(ValueError,'duplicate'):
            bind_reviews([grade(row),grade(row)],[row])

    def test_test_to_dev_reassignment_is_rejected(self):
        row={**candidate(), 'unique_id':'test/algebra/fixture.json','split_assignment':'locked_test'}
        with self.assertRaisesRegex(ValueError,'assignment'):
            bind_reviews([grade(row,unique_id=row['unique_id'],split_assignment='development')],[row])

    def test_rejected_or_unconfirmed_targets_do_not_enter_training(self):
        rows=[candidate(i,problem=f'Find all real roots of x squared equals {i+4}.') for i in range(3)]
        reviews={r['id']:grade(r) for r in rows}
        reviews[rows[0]['id']]['status']='rejected'
        reviews[rows[1]['id']]['category_confirmed']=False
        self.assertEqual([rows[2]['id']],[r['id'] for r in select_reviewed_training(rows,reviews,{},targets={'cases':1})])

    def test_secondary_rejection_and_unreviewed_flags_block_selection(self):
        rows=[candidate(i,problem=f'Find all real roots of x squared equals {i+4}.') for i in range(2)]
        reviews={r['id']:grade(r) for r in rows}
        reviews[rows[0]['id']]['flags']=['A case may be missing.']
        secondary={rows[1]['id']:grade(rows[1],status='rejected')}
        with self.assertRaisesRegex(ValueError,'Not enough'):
            select_reviewed_training(rows,reviews,secondary,targets={'cases':1})


class SplitSafety(unittest.TestCase):
    def test_unicode_whitespace_and_latex_style_duplicates_are_excluded(self):
        a={'problem':r'Find $\left(\dfrac{１}{2}\right)$.'}
        b={'problem':r'Find $ ( \frac{1}{2} ) $.'}
        self.assertEqual(lexical_fingerprint(a['problem']),lexical_fingerprint(b['problem']))
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            assert_disjoint([[a],[b]],set(),set())

    def test_prior_exposure_is_rejected(self):
        row=candidate()
        with self.assertRaisesRegex(ValueError,'Prior'):
            assert_disjoint([[row]],{row['id']},set())
        with self.assertRaisesRegex(ValueError,'Prior'):
            assert_disjoint([[row]],set(),{lexical_fingerprint(row['problem'])})

    def test_source_equation_cases_environment_is_not_case_coverage(self):
        category,tags=category_tags('Solve the two linear equations.',r'Solve \begin{cases}x+y=2\\x-y=0\end{cases} to obtain x=y=1.')
        self.assertEqual(category,'general')
        self.assertNotIn('cases',tags)
        self.assertEqual(category_tags('Solve the equation.', 'There are two cases: x=0 and x is nonzero.')[0],'cases')

    def test_eval_selection_preserves_frozen_split(self):
        rows=[]
        reviews={}
        for i in range(4):
            row={**candidate(i,problem=f'Compute the positive square root of {i+1}.'),
                 'split_assignment':'development' if i%2==0 else 'locked_test'}
            rows.append(row); reviews[row['id']]=grade(row)
        chosen=select_reviewed_math(rows,reviews,'locked_test',2)
        self.assertEqual([1,3],[r['candidate_index'] for r in chosen])

    def test_frozen_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); output=root/'data'; output.mkdir()
            evidence=output/'manifest.json'; evidence.write_text('retained evidence')
            with self.assertRaises(FileExistsError):
                freeze(root/'prep',output,root/'locked')
            self.assertEqual(evidence.read_text(),'retained evidence')

    def test_training_and_locked_directories_cannot_overlap(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(ValueError,'separate'):
                freeze(root/'prep',root/'data',root/'data'/'locked')

    def test_complete_chat_rejects_overlength_without_truncating(self):
        class Tokenizer:
            def apply_chat_template(self,messages,**kwargs):
                return [1,2] if kwargs['add_generation_prompt'] else [1,2,3,4,5]
        self.assertIsNone(encode_example(candidate(),Tokenizer(),4))
        row=encode_example(candidate(),Tokenizer(),5)
        self.assertEqual(row['input_ids'],[1,2,3,4,5])
        self.assertEqual(row['labels'],[-100,-100,3,4,5])


class SupplementarySelection(unittest.TestCase):
    def test_generic_arithmetic_and_positive_integer_wording_do_not_qualify(self):
        self.assertIsNone(supplementary_category('How many slices did Ron eat?', 'Multiply thirty by eighty percent to obtain twenty-four slices.'))
        self.assertIsNone(supplementary_category('Find the positive integer n in n+3=9.', 'Subtract three from both sides to obtain n=6.'))
        self.assertIsNone(supplementary_category('Find the smallest of the ages 12,15 and20.', 'Twelve is the smallest of the three ages.'))

    def test_geometry_bars_and_linear_systems_do_not_qualify(self):
        self.assertIsNone(supplementary_category('Find |AB| for A(1,2) and B(4,6).', 'The distance formula yields sqrt(9+16)=5.'))
        self.assertIsNone(supplementary_category('Solve the linear system.', r'Use \begin{cases}x+y=2\\x-y=0\end{cases} to obtain x=y=1.'))

    def test_actual_branches_bounds_and_combinatorics_qualify(self):
        examples=[('Find all real solutions of |x-2|=3.', 'There are two cases: x-2=3 gives x=5, or x-2=-3 gives x=-1.','cases'),
                  ('Find the minimum value of x^2-4x+7.', 'Completing the square gives (x-2)^2+3 >= 3, and equality holds when x=2.','bounds'),
                  ('How many subsets of size3 can be chosen from7 objects?', r'The binomial coefficient \binom{7}{3}=35 counts these subsets.','counting')]
        for question,solution,expected in examples:
            self.assertEqual(supplementary_category(question,solution)[0],expected)

    def fixture(self,root):
        initial={**candidate(),'lexical_fingerprint':lexical_fingerprint(candidate()['problem'])}
        extra={**candidate(1,problem='Find all real solutions of x squared equals nine.'),'lexical_fingerprint':lexical_fingerprint('Find all real solutions of x squared equals nine.')}
        def write_rows(name,rows):
            (root/name).write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
        write_rows('training-candidates.jsonl',[initial])
        draft={'instructions_sha256':'a'*64}
        (root/'draft-manifest.json').write_text(json.dumps(draft),encoding='utf-8')
        label='training-supplement-001'
        candidate_name=label+'-candidates.jsonl'
        packets=[f'{label}-reviewer-{i}.jsonl' for i in (1,2,3)]
        write_rows(candidate_name,[extra])
        for i,name in enumerate(packets): write_rows(name,[extra] if i==0 else [])
        names=[candidate_name]+packets
        manifest={'status':'draft_review_required','sequence':1,'initial_draft_manifest_sha256':hashlib.sha256((root/'draft-manifest.json').read_bytes()).hexdigest(),
                  'previous_supplement_manifest_sha256':None,'instructions_sha256':'a'*64,'candidate_file':candidate_name,'rows':1,
                  'review_packet_files':packets,'review_grade_files':[f'{label}-reviewer-{i}-grades.jsonl' for i in (1,2,3)],
                  'files':{n:{'sha256':hashlib.sha256((root/n).read_bytes()).hexdigest()} for n in names}}
        path=root/(label+'-manifest.json')
        path.write_text(json.dumps(manifest),encoding='utf-8')
        return draft,manifest,path,initial,extra

    def test_supplement_is_bound_to_initial_draft(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); draft,m,path,_,_=self.fixture(root)
            m['initial_draft_manifest_sha256']='0'*64
            path.write_text(json.dumps(m),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'immutable draft chain'):
                load_training_inputs(root,draft)

    def test_supplement_packet_content_must_match_canonical_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); draft,m,path,_,extra=self.fixture(root)
            name=m['review_packet_files'][0]
            extra['solution']='Changed source text must never be reviewed under the original binding.'
            (root/name).write_text(json.dumps(extra)+'\n',encoding='utf-8')
            m['files'][name]['sha256']=hashlib.sha256((root/name).read_bytes()).hexdigest()
            path.write_text(json.dumps(m),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'reviewer text'):
                load_training_inputs(root,draft)

    def test_supplement_grade_coverage_cannot_be_omitted(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); draft,_,_,initial,_=self.fixture(root)
            rows,grade_paths,manifests=load_training_inputs(root,draft)
            self.assertEqual(len(rows),2)
            self.assertEqual(len(grade_paths),6)
            self.assertEqual(len(manifests),1)
            with self.assertRaisesRegex(ValueError,'Every'):
                bind_reviews([grade(initial)],rows)

    def test_supplement_duplicate_original_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); draft,m,path,initial,_=self.fixture(root)
            initial['candidate_index']=1
            name=m['candidate_file']
            (root/name).write_text(json.dumps(initial)+'\n',encoding='utf-8')
            m['files'][name]['sha256']=hashlib.sha256((root/name).read_bytes()).hexdigest()
            path.write_text(json.dumps(m),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'duplicates'):
                load_training_inputs(root,draft)


class FormalDemonstrationExclusions(unittest.TestCase):
    def test_formal_exact_and_lexical_matches_are_rejected_with_ids(self):
        row=candidate(problem='Find $\\left(\\dfrac{1}{2}\\right)$.')
        other=candidate(problem='Find $(\\frac{1}{2})$.')
        with self.assertRaisesRegex(ValueError,row['id']):
            assert_no_formal_overlap([[row]],{row['id']},set())
        with self.assertRaisesRegex(ValueError,other['id']):
            assert_no_formal_overlap([[other]],set(),{lexical_fingerprint(row['problem'])})

    def test_formal_problem_bytes_must_match_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); directory=root/'lean/examples/pilot004'; directory.mkdir(parents=True)
            cases=[]
            for i in range(6):
                path=directory/f'control_{i}.problem.txt'; path.write_text(f'Unique formal control number {i}.',encoding='utf-8')
                cases.append({'id':f'control_{i}','files':{'problem.txt':hashlib.sha256(path.read_bytes()).hexdigest()}})
            (directory/'manifest.json').write_text(json.dumps({'cases':cases}),encoding='utf-8')
            ids,fp,evidence=formal_demo_exclusions(root)
            self.assertEqual((len(ids),len(fp),len(evidence['cases'])),(6,6,6))
            (directory/'control_0.problem.txt').write_text('Changed question.',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'bytes changed'):
                formal_demo_exclusions(root)


if __name__=='__main__': unittest.main()
