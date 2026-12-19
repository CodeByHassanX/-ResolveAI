import Document, { Html, Head, Main, NextScript } from "next/document";

export default class ResolveDocument extends Document {
  static async getInitialProps(ctx) {
    const props = await Document.getInitialProps(ctx);
    return { ...props, research: ctx.pathname === "/research" };
  }

  render() {
    return (
      <Html lang="en" dir="ltr">
        <Head>
          <link
            rel="stylesheet"
            href={this.props.research ? "/style.css" : "/demo.css"}
          />
          <link rel="stylesheet" href="/languages.css" />
        </Head>
        <body>
          <Main />
          <NextScript />
        </body>
      </Html>
    );
  }
}
