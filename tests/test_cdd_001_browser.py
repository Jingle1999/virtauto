"""Optional real-browser checks: requires playwright and Chromium (or CHROMIUM_PATH)."""
import os
from pathlib import Path
import pytest

playwright = pytest.importorskip('playwright.sync_api')
ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(scope='module')
def browser_page():
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'), args=['--no-sandbox'])
        yield browser, 'https://cdd.test/industrymodel.html'
        browser.close()

def serve_repository(page):
    # Browser request interception serves exact repository bytes, without a network dependency.
    def serve(route):
        relative = route.request.url.removeprefix('https://cdd.test/').split('?')[0]
        path = (ROOT / relative).resolve()
        if path.is_relative_to(ROOT) and path.is_file():
            route.fulfill(path=str(path))
        else:
            route.fulfill(status=404, body='missing')
    page.route('**/*', lambda route: route.abort())
    page.route('https://cdd.test/**', serve)

@pytest.mark.parametrize('width', [1280, 390])
def test_scenarios_and_filter(browser_page, width):
    browser, url = browser_page
    page = browser.new_page(viewport={'width': width, 'height': 900})
    try:
        serve_repository(page)
        page.goto(url)
        page.locator('#cdd-controls').wait_for(state='visible')
        content = page.locator('#cdd-content')
        for scenario, expected, version, applicability in [('S01','ALLOW',1,'ASSUMED_VALID'),('S02','BLOCK',1,'ASSUMED_VALID'),('S03','Not available',2,'UNKNOWN')]:
            page.select_option('#cdd-scenario', scenario)
            text = content.inner_text()
            assert f'Current physical state version: {version}' in text
            assert f'Illustrative expectation only (not evaluated or authorized): {expected}' in text
            assert 'Governance status: NOT_EVALUATED' in text
            assert 'Operational evaluated decision: Not available' in text
            assert f'Synthetic verdict: {dict(S01="ALLOW",S02="BLOCK",S03="HOLD")[scenario]}' in text
            assert 'No operational authorization or physical execution' in text
            assert content.locator('details.cdd-artifact').count() == (5 if scenario == 'S03' else 2)
            assert 'Operational Audit Trace: Not available' in text
            assert 'Actual handover: NOT_OBSERVED' in text
            assert content.locator(f'[data-status="{applicability}"]').count() == 3
            assert content.locator('details.cdd-edge').count() == 30
            if scenario == 'S02': assert 'Dent exceeds tolerance' in text
            if scenario == 'S03': assert 'rework_completed: V1 → V2' in text
        for status, count in [('documented',2),('unresolved',2),('assumed',26),('all',30)]:
            page.select_option('#cdd-filter',status)
            assert content.locator('details.cdd-edge').count() == count
        content.locator('details.cdd-edge summary').first.click()
        assert content.locator('details[open]').count() == 1
    finally:
        page.close()

def test_missing_source_fails_closed(browser_page):
    browser, url = browser_page
    page = browser.new_page()
    try:
        serve_repository(page)
        page.route('**/docs/cdd_001/scenarios.json', lambda route: route.fulfill(status=404, body='missing'))
        page.goto(url)
        page.wait_for_function("document.querySelector('#cdd-status').textContent.includes('CDD unavailable')")
        assert page.locator('#cdd-controls').is_hidden()
        assert page.locator('#cdd-content').inner_text() == ''
    finally:
        page.close()

@pytest.mark.parametrize('mutation', ['missing','mismatch','authorization'])
def test_invalid_evaluation_fails_closed(browser_page, mutation):
    import json
    browser, url = browser_page
    page = browser.new_page()
    try:
        serve_repository(page)
        result=json.loads((ROOT/'docs/cdd_001/outputs/s01_evaluation.json').read_text())
        if mutation=='mismatch': result['evaluation_trace']['verdict']='BLOCK'
        if mutation=='authorization': result['decision_object']['governance']['authorization']=True
        page.route('**/outputs/s01_evaluation.json',lambda route: route.fulfill(status=404 if mutation=='missing' else 200, json=result))
        page.goto(url)
        page.wait_for_function("document.querySelector('#cdd-status').textContent.includes('CDD unavailable')")
        assert page.locator('#cdd-content').inner_text()==''
        assert page.locator('#cdd-controls').is_hidden()
    finally:
        page.close()

@pytest.mark.parametrize('width', [1280,390])
def test_simulation_paths(browser_page,width):
    browser,url=browser_page
    page=browser.new_page(viewport={'width':width,'height':900})
    try:
        serve_repository(page)
        page.goto(url)
        page.locator('#cdd-controls').wait_for(state='visible')
        assert page.locator('#cdd-simulation').count()==0
        page.select_option('#cdd-scenario','S03')
        panel=page.locator('#cdd-simulation')
        for case,verdict in [('SIM-01','HOLD'),('SIM-02','HOLD'),('SIM-03','ALLOW'),('SIM-04','BLOCK')]:
            page.select_option('#cdd-simulation-case',case)
            assert panel.locator('.cdd-simulation-comparison h4').all_text_contents()==['HOLD',verdict]
            assert panel.locator('details').count()==3
        panel.locator('summary').last.click()
        assert panel.locator('details[open]').count()==1
        page.select_option('#cdd-scenario','S02')
        assert page.locator('#cdd-simulation').count()==0
    finally:
        page.close()

@pytest.mark.parametrize('mutation',['missing','tampered'])
def test_invalid_simulation_isolated(browser_page,mutation):
    browser,url=browser_page
    page=browser.new_page()
    try:
        serve_repository(page)
        page.route('**/sim-03_simulation.json',lambda route:route.fulfill(status=404 if mutation=='missing' else 200,body='{}'))
        page.goto(url)
        page.locator('#cdd-controls').wait_for(state='visible')
        page.select_option('#cdd-scenario','S03')
        assert 'Simulation unavailable' in page.locator('#cdd-simulation').inner_text()
        assert page.locator('#cdd-simulation-case').count()==0
        assert 'Synthetic verdict: HOLD' in page.locator('#cdd-content').inner_text()
    finally:
        page.close()
