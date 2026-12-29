import Link from "next/link";
import { Suspense } from "react";

import CategoryNav from "@/components/CategoryNav";
import SearchBar from "@/components/SearchBar";
import { SITE_NAME } from "@/lib/site";


export default function Header() {
    return (
        <header className="site-header">
            <div className="site-header-content">
                <Link
                    className="site-logo"
                    href="/"
                >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                        src="/logo.svg"
                        alt=""
                        width={32}
                        height={32}
                    />
                    {SITE_NAME}
                </Link>

                <Suspense fallback={null}>
                    <SearchBar />
                </Suspense>
            </div>

            <Suspense fallback={<div className="category-nav" />}>
                <CategoryNav />
            </Suspense>
        </header>
    );
}
