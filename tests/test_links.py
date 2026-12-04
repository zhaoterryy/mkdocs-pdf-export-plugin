import unittest

from bs4 import BeautifulSoup

from mkdocs_pdf_export_plugin.preprocessor import get_combined
from mkdocs_pdf_export_plugin.preprocessor.links.transform import (
    transform_href,
)


class TransformHrefTests(unittest.TestCase):
    def test_directory_page_links(self):
        source = 'guide/source/'
        cases = [
            ('#overview', '#guide/source/:overview'),
            ('../target/#details', '#guide/target/:details'),
            ('../target/', '#guide/target/:'),
            ('../../reference/target/#details', '#reference/target/:details'),
            ('../../reference/target/', '#reference/target/:'),
            ('../nested/../target/#details', '#guide/target/:details'),
            ('../../', '#:'),
            ('..', '#guide/:'),
            ('.', '#guide/source/:'),
            ('#', '#guide/source/:'),
            ('', '#guide/source/:'),
            ('../target/?view=print#details', '#guide/target/:details'),
        ]
        for href, expected in cases:
            with self.subTest(href=href):
                self.assertEqual(transform_href(href, source), expected)

    def test_html_page_links(self):
        source = 'guide/source.html'
        cases = [
            ('#overview', '#guide/source:overview'),
            ('target.html#details', '#guide/target:details'),
            ('target.html', '#guide/target:'),
            ('../reference/target.html#details', '#reference/target:details'),
            ('../reference/target.html', '#reference/target:'),
            ('target.htm#details', '#guide/target:details'),
            ('target.html#heading.with.dots',
             '#guide/target:heading.with.dots'),
            ('target.html#caf%C3%A9', '#guide/target:caf\u00e9'),
        ]
        for href, expected in cases:
            with self.subTest(href=href):
                self.assertEqual(transform_href(href, source), expected)

    def test_fragment_contents_are_not_parsed_as_file_paths(self):
        source = 'guide/source/'
        cases = [
            ('#heading.with.dots', '#guide/source/:heading.with.dots'),
            ('#section/details', '#guide/source/:section/details'),
            ('#caf%C3%A9', '#guide/source/:caf\u00e9'),
            ('../target/#heading.with.dots',
             '#guide/target/:heading.with.dots'),
            ('../target/#caf%C3%A9', '#guide/target/:caf\u00e9'),
        ]
        for href, expected in cases:
            with self.subTest(href=href):
                self.assertEqual(transform_href(href, source), expected)

    def test_external_and_non_page_links_are_unchanged(self):
        links = [
            'https://example.com/target/#details',
            'http://example.com/target/',
            '//example.com/target/#details',
            'mailto:someone@example.com',
            '../downloads/report.pdf',
            '../downloads/archive.zip',
            '../images/diagram.png',
            '../downloads/data.csv',
        ]
        for href in links:
            with self.subTest(href=href):
                self.assertEqual(transform_href(href, 'guide/source/'), href)


class CombinedDocumentLinkTests(unittest.TestCase):
    def prepare(self, url, body):
        soup = BeautifulSoup(
            '<html><head></head><body>' + body + '</body></html>',
            'html.parser',
        )
        return get_combined(soup, 'file:///tmp/site/', url)

    def test_directory_links_match_destination_document_ids(self):
        source = self.prepare('guide/source/', '''
            <h1 id="overview">Source page</h1>
            <a href="#overview">Current heading</a>
            <a href="../../reference/target/#details">Target heading</a>
            <a href="../../reference/target/">Target beginning</a>
            <a href="../../">Home</a>
            <a href="https://example.com/">External</a>
            <a href="../downloads/report.pdf">Download</a>
        ''')
        target = self.prepare('reference/target/', '''
            <h1 id="target">Target page</h1>
            <h2 id="details">Details</h2>
        ''')
        home = self.prepare('', '<h1 id="home">Home page</h1>')
        ids = {
            element['id']
            for document in (source, target, home)
            for element in document.find_all(id=True)
        }
        hrefs = [element['href'] for element in source.find_all('a')]
        self.assertEqual(hrefs, [
            '#guide/source/:overview',
            '#reference/target/:details',
            '#reference/target/:',
            '#:',
            'https://example.com/',
            '../downloads/report.pdf',
        ])
        for href in hrefs:
            if href.startswith('#'):
                self.assertIn(href[1:], ids)

    def test_html_links_match_destination_document_ids(self):
        source = self.prepare('guide/source.html', '''
            <h1 id="overview">Source page</h1>
            <a href="#overview">Current heading</a>
            <a href="../reference/target.html#details">Target heading</a>
            <a href="../reference/target.html">Target beginning</a>
        ''')
        target = self.prepare('reference/target.html', '''
            <h1 id="target">Target page</h1>
            <h2 id="details">Details</h2>
        ''')
        ids = {
            element['id']
            for document in (source, target)
            for element in document.find_all(id=True)
        }
        hrefs = [element['href'] for element in source.find_all('a')]
        self.assertEqual(hrefs, [
            '#guide/source:overview',
            '#reference/target:details',
            '#reference/target:',
        ])
        for href in hrefs:
            self.assertIn(href[1:], ids)


if __name__ == '__main__':
    unittest.main()
