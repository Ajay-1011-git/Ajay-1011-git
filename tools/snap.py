"""Screenshot an SVG tile at chosen moments: python3 snap.py file.svg out_prefix width t1 t2 ..."""
import asyncio, sys
from playwright.async_api import async_playwright

JS = """(t)=>{const s=document.querySelector('svg'); s.pauseAnimations(); s.setCurrentTime(t);
for(const a of document.getAnimations()){a.pause(); a.currentTime=t*1000;} return true}"""

async def main(path, prefix, times, width):
    svg = open(path).read()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1200, "height": 900})
        await pg.set_content('<html><body style="margin:0">' + svg + '</body></html>')
        await pg.wait_for_timeout(300)
        for t in times:
            await pg.evaluate(JS, float(t))
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=f"{prefix}_{t}.png", full_page=True, timeout=120000, scale="css")
        await b.close()

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[4:], int(sys.argv[3])))
