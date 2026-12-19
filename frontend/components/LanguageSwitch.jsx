export default function LanguageSwitch() {
  return (
    <div
      aria-label="Language / زبان"
      className="languages"
      dir="ltr"
      role="group"
    >
      <button
        disabled
        aria-pressed="true"
        data-language="en"
        lang="en"
        type="button"
      >
        English
      </button>
      <button
        disabled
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
