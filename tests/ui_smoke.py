from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 for route in ['/','/about','/services','/government','/fedservices','/careers','/contact','/quote','/privacy','/terms']:
  r=page.goto('http://127.0.0.1:3000'+route)
  assert r.status==200,route
  assert page.locator('h1').count()==1,route
  assert page.locator('header').count()==1 and page.locator('footer').count()==1
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),route
 page.goto('http://127.0.0.1:3000/')
 page.screenshot(path='/tmp/pen-desktop.png',full_page=True)
 page.set_viewport_size({'width':390,'height':844})
 for route in ['/','/about','/services','/government','/careers','/contact','/quote']:
  page.goto('http://127.0.0.1:3000'+route)
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),route
 page.goto('http://127.0.0.1:3000/')
 page.get_by_role('button',name='Open menu').click()
 page.get_by_role('navigation',name='Mobile navigation').get_by_role('link',name='Careers').click()
 page.wait_for_url('**/careers')
 page.get_by_role('navigation',name='Mobile navigation').wait_for(state='hidden')
 page.screenshot(path='/tmp/pen-mobile.png',full_page=True)
 page.route('**/api/forms/careers',lambda r:r.fulfill(status=201,content_type='application/json',body='{"success":true}'))
 for name,value in [('first_name','Test'),('last_name','User'),('email','test@example.com'),('phone','555-0100'),('message','Test application')]:page.locator('#'+name).fill(value)
 page.locator('#position').select_option('Other')
 page.locator('[name=consent]').check()
 page.get_by_role('button',name='Submit application').click()
 page.get_by_role('status').wait_for(state='visible')
 assert not errors,errors
 print('All desktop/mobile route and mock form checks passed')
 b.close()
