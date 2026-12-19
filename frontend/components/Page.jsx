import Head from "next/head";
import { useEffect } from "react";
import { useRouter } from "next/router";
import SiteHeader from "./SiteHeader";
import SiteFooter from "./SiteFooter";

// Full document navigation intentionally resets staff credentials between screens.
// Attach the existing browser controllers only after React has hydrated the page.
export default function Page({ title, research = false, children }) {
  const { pathname } = useRouter();
  useEffect(() => {
    if (research) require("../lib/research");
    else require("../lib/demo");
  }, [research]);
  return (
    <>
      <Head>
        <title>{title}</title>
      </Head>
      {!research && (
        <SiteHeader active={pathname === "/demo" ? "/" : pathname} />
      )}
      {children}
      {!research && <SiteFooter />}
    </>
  );
}
