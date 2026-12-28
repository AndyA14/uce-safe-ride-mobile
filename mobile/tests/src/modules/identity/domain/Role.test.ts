import { isRole } from '@modules/identity/domain/Role';

it.each(['STUDENT', 'DRIVER', 'ADMIN', 'SUPPORT'])('reconoce el rol %s', role => {
    expect(isRole(role)).toBe(true);
});