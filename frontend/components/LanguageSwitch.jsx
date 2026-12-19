export default function LanguageSwitch() {
  return (
    <div
      aria-label="Language / زبان"
      className="languages"
      dir="ltr"
      role="group"
    >
      <button aria-pressed="true" data-language="en" lang="en" type="button">
        English
      </button>
      <button
        aria-pressed="false"
        data-language="ur"
        dir="rtl"
        lang="ur"
        type="button"
      >
        اردو
      </button>
    </div>
  );
}
